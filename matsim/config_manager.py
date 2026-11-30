# SPDX-License-Identifier: GPL-3.0-or-later
"""
MATSim configuration file manager
Handles loading templates and generating customized config.xml files
"""

import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Optional
import logging

from matsim import versions

logger = logging.getLogger(__name__)

# The vehiclesSource that reads one vehicle type per network mode. Defined here
# rather than imported from models.freight so config_manager keeps no
# dependency on the modelling stack.
VEHICLES_SOURCE = 'modeVehicleTypesFromVehiclesData'


def _xml_value(value) -> str:
    """A config value as MATSim's XML expects it.

    Python writes a JSON true as "True", which MATSim's reflective config
    parser rejects ("Incorrect value of the boolean parameter: True") and the
    run stops at config load (found 2026-11-25 with
    eventsManager.oneThreadPerHandler). Booleans become "true"/"false".
    """
    if isinstance(value, bool):
        return 'true' if value else 'false'
    return str(value)


class ConfigManager:
    """Manage MATSim configuration files"""

    def __init__(self, config: Dict, config_dir: Optional[Path] = None):
        """
        Initialize config manager

        Args:
            config: Main configuration dictionary from config.json
            config_dir: Directory containing the region's config.json. Used by
                _fixup_data_paths to resolve relative network/plans/transit
                file references. NOT used for config.xml template lookup -
                the template is always the global default at
                matsim/configs/{mode}/config.xml. The region's JSON config
                (specifically matsim.configurable_params) is the single
                source of truth for per-region parameter values.
        """
        self.config = config
        self.matsim_config = config.get('matsim', {})
        self.config_dir = config_dir

    def get_template_path(self, mode: Optional[str] = None) -> Path:
        """
        Get path to the base MATSim config template for the specified mode.

        Per-region parameter overrides live in the region's config.json under
        matsim.configurable_params and are applied on top of this template
        at experiment time (see generate_config). This method intentionally
        does NOT consult any region-specific config.xml - the JSON is the
        single source of truth.

        Args:
            mode: Simulation mode ('basic', 'uber', etc.). If None, uses
                  config default.

        Returns:
            Path to config template file
        """
        if mode is None:
            mode = self.matsim_config.get('mode', 'basic')

        template_path = Path(__file__).parent / 'configs' / mode / 'config.xml'
        if not template_path.exists():
            raise FileNotFoundError(f"Config template not found: {template_path}")

        logger.info(f"Using config template: {template_path}")
        return template_path

    def load_template(self, mode: Optional[str] = None) -> ET.ElementTree:
        """
        Load config template XML

        Args:
            mode: Simulation mode

        Returns:
            ElementTree object
        """
        template_path = self.get_template_path(mode)
        tree = ET.parse(template_path)
        return tree

    @staticmethod
    def _require_module(tree: ET.ElementTree, module_name: str, param_key: str):
        """Fail when a configurable_params key names a module the template lacks.

        Parameters may be created on demand (MATSim defaults anything absent),
        but a module that does not exist is almost always a typo in the key --
        "_qsim.stuckTime_help" splitting into the module "_qsim" is exactly the
        case this catches. Failing here costs nothing; failing later costs a
        run.
        """
        root = tree.getroot()
        if any(m.get('name') == module_name for m in root.findall('module')):
            return
        known = sorted(m.get('name') for m in root.findall('module') if m.get('name'))
        raise KeyError(
            f"configurable_params key '{param_key}' names module "
            f"'{module_name}', which is not in the base template. "
            f"Known modules: {', '.join(known)}. Fix the key, or add the "
            f"module to matsim/configs/{{mode}}/config.xml."
        )

    def _set_or_add_parameter(
        self,
        tree: ET.ElementTree,
        module_name: str,
        param_name: str,
        param_value: str
    ):
        """Set a parameter, creating it if the template does not define it.

        Unlike update_parameter, a missing param is not an error here. Some
        templates leave optional MATSim settings out (or commented out), in
        which case MATSim applies its own default silently. For settings where
        that default is undesirable — per-iteration output being the case in
        point — the value has to be written explicitly regardless of which
        template revision is deployed.
        """
        root = tree.getroot()

        target_module = None
        for module in root.findall('module'):
            if module.get('name') == module_name:
                target_module = module
                break

        if target_module is None:
            logger.warning(
                f"Module '{module_name}' not in template; cannot set "
                f"'{param_name}'"
            )
            return

        for param in target_module.findall('param'):
            if param.get('name') == param_name:
                param.set('value', param_value)
                return

        ET.SubElement(target_module, 'param',
                      {'name': param_name, 'value': param_value})
        logger.debug(f"Added missing param {module_name}.{param_name} = {param_value}")

    def update_parameter(
        self,
        tree: ET.ElementTree,
        module_name: str,
        param_name: str,
        param_value: str
    ):
        """
        Update a parameter value in the config XML.

        Raises:
            KeyError: if the named module or param does not exist in the
                template. This is a hard error rather than a silent warning -
                a missing target almost always means a typo in
                configurable_params or a base template that is out of date.
                Add the <param> to matsim/configs/{mode}/config.xml or
                remove the offending key from configurable_params.

        Args:
            tree: ElementTree object
            module_name: Name of the module (e.g., 'global', 'controller')
            param_name: Name of the parameter
            param_value: New value for the parameter
        """
        root = tree.getroot()

        target_module = None
        for module in root.findall('module'):
            if module.get('name') == module_name:
                target_module = module
                break

        if target_module is None:
            raise KeyError(
                f"configurable_params target module not found in base "
                f"template: <module name=\"{module_name}\"> (param "
                f"{param_name}={param_value}). Add the module to "
                f"matsim/configs/<mode>/config.xml or remove "
                f"{module_name}.{param_name} from configurable_params."
            )

        for param in target_module.findall('param'):
            if param.get('name') == param_name:
                param.set('value', str(param_value))
                logger.debug(f"Updated {module_name}.{param_name} = {param_value}")
                return

        raise KeyError(
            f"configurable_params target param not found in base template: "
            f"<param name=\"{param_name}\"> inside <module name=\"{module_name}\"> "
            f"(value {param_value}). Add the <param> to "
            f"matsim/configs/<mode>/config.xml or remove "
            f"{module_name}.{param_name} from configurable_params."
        )

    def update_mode_param(
        self,
        tree: ET.ElementTree,
        mode: str,
        param_name: str,
        param_value: str,
    ):
        """Update a per-mode scoring parameter inside scoring/scoringParameters/modeParams.

        The MATSim scoring module nests mode-specific scoring under
        ``<parameterset type="scoringParameters"><parameterset type="modeParams">``
        keyed by ``<param name="mode" value="..."/>``. The flat
        ``module.parameter`` addressing in :meth:`update_parameter` cannot
        reach these nodes, so we walk into them explicitly and either update
        the existing param or insert a new one.
        """
        root = tree.getroot()
        scoring_module = None
        for module in root.findall('module'):
            if module.get('name') == 'scoring':
                scoring_module = module
                break
        if scoring_module is None:
            logger.warning(f"scoring module missing — cannot set modeParams.{mode}.{param_name}")
            return

        scoring_params = scoring_module.find("parameterset[@type='scoringParameters']")
        if scoring_params is None:
            logger.warning(f"scoringParameters missing — cannot set modeParams.{mode}.{param_name}")
            return

        target_block = None
        for ps in scoring_params.findall("parameterset[@type='modeParams']"):
            mode_param = ps.find("param[@name='mode']")
            if mode_param is not None and mode_param.get('value') == mode:
                target_block = ps
                break

        if target_block is None:
            target_block = ET.SubElement(scoring_params, 'parameterset', {'type': 'modeParams'})
            ET.SubElement(target_block, 'param', {'name': 'mode', 'value': mode})
            logger.info(f"Created new modeParams block for mode={mode}")

        existing = target_block.find(f"param[@name='{param_name}']")
        if existing is not None:
            existing.set('value', str(param_value))
        else:
            ET.SubElement(target_block, 'param', {'name': param_name, 'value': str(param_value)})
        logger.info(f"Applied scoring.modeParams.{mode}.{param_name} = {param_value}")

    def update_scoring_param(
        self,
        tree: ET.ElementTree,
        param_name: str,
        param_value: str,
    ):
        """Update a top-level scoringParameters param (e.g. waitingPt, performing).

        These live one level above modeParams: scoring/scoringParameters/<param>.
        """
        root = tree.getroot()
        scoring_module = None
        for module in root.findall('module'):
            if module.get('name') == 'scoring':
                scoring_module = module
                break
        if scoring_module is None:
            logger.warning(f"scoring module missing — cannot set scoring.{param_name}")
            return

        scoring_params = scoring_module.find("parameterset[@type='scoringParameters']")
        if scoring_params is None:
            logger.warning(f"scoringParameters missing — cannot set scoring.{param_name}")
            return

        existing = scoring_params.find(f"param[@name='{param_name}']")
        if existing is not None:
            existing.set('value', str(param_value))
        else:
            ET.SubElement(scoring_params, 'param', {'name': param_name, 'value': str(param_value)})
        logger.info(f"Applied scoring.{param_name} = {param_value}")

    # ── Generic parameterset helpers ────────────────────────────────────────
    #
    # MATSim nests much of its configuration in <parameterset> blocks keyed by
    # an inner <param>, which the flat module.parameter addressing above cannot
    # reach. update_mode_param already does this for modeParams; these do the
    # same for activityParams and strategysettings. They are deliberately
    # generic — nothing here is freight-specific — so other features can add
    # activity types or per-subpopulation strategies without new plumbing.

    def _get_scoring_parameterset(self, tree: ET.ElementTree) -> Optional[ET.Element]:
        """Return the <parameterset type="scoringParameters"> node, or None."""
        root = tree.getroot()
        scoring_module = next(
            (m for m in root.findall('module') if m.get('name') == 'scoring'),
            None,
        )
        if scoring_module is None:
            return None
        return scoring_module.find("parameterset[@type='scoringParameters']")

    def add_activity_params(
        self,
        tree: ET.ElementTree,
        activity_type: str,
        params: Dict[str, str],
    ) -> None:
        """Register scoring parameters for one activity type.

        MATSim scores every activity it encounters and fails on an activity
        type it has no parameters for, so any generator that introduces a new
        activity type must declare it here.

        An existing block for the same type is updated rather than duplicated:
        two activityParams with the same activityType is a MATSim startup
        error, and this method may run over a template that already has one.
        """
        scoring_params = self._get_scoring_parameterset(tree)
        if scoring_params is None:
            logger.warning(
                f"scoringParameters missing — cannot register activity "
                f"'{activity_type}'"
            )
            return

        target = None
        for ps in scoring_params.findall("parameterset[@type='activityParams']"):
            type_param = ps.find("param[@name='activityType']")
            if type_param is not None and type_param.get('value') == activity_type:
                target = ps
                break

        if target is None:
            # Insert before the modeParams blocks to keep the template readable;
            # MATSim itself does not care about parameterset order.
            target = ET.Element('parameterset', {'type': 'activityParams'})
            ET.SubElement(target, 'param',
                          {'name': 'activityType', 'value': activity_type})
            insert_at = len(scoring_params)
            for idx, child in enumerate(scoring_params):
                if child.get('type') == 'modeParams':
                    insert_at = idx
                    break
            scoring_params.insert(insert_at, target)

        for name, value in params.items():
            existing = target.find(f"param[@name='{name}']")
            if existing is not None:
                existing.set('value', _xml_value(value))
            else:
                ET.SubElement(target, 'param',
                              {'name': name, 'value': _xml_value(value)})

        logger.info(f"Registered scoring activityParams for '{activity_type}'")

    def apply_survey_activity_params(self, tree: ET.ElementTree) -> None:
        """Write survey-derived typicalDuration for every human activity type.

        typicalDuration is where an activity's utility peaks under MATSim's
        default 'relative' score computation, so a value that disagrees with
        the demand actually generated makes replanning pull against the
        plans. The base template used to hardcode seven activity types at one
        region's numbers; measured against NHTS those were out by up to 3.3x
        (Social 60 min against an observed 196, School 150 against 430), and
        being hardcoded they could not be right for more than one region
        anyway.

        The durations come from ``matsim._survey_typical_durations``, which
        the plan-generation step stashes on the config after fitting the
        activity duration model. That is also why this is a no-op on the
        early config write: the model does not exist yet. The pre-flight
        config keeps MATSim's own defaults, and the write before the
        simulation carries the real numbers.

        openingTime, closingTime and minimalDuration are also written, from
        ``matsim._survey_activity_params``, which the same plan-generation
        step derives from the same fitted model. Leaving them undefined is
        not neutral: verified against this repo's matsim_25.jar an omitted
        one serialises as "undefined" and applies no constraint, so with
        performing=+6.0 an activity keeps paying for as long as an agent
        sits at it. Measured on Birmingham (bham_stage1e_50iter) that ran
        Shopping to 3.36x its typicalDuration, Other to 2.19x and Social to
        1.94x, and the accumulated lateness pushed evening counts from 1.14x
        observed at hour 18 to 3.10x by hour 23.

        Home is excluded upstream and stays undefined here. Its overnight
        stay wraps midnight so a 0-24 window is meaningless, and a Home
        minimalDuration is exactly what once penalised every mid-day return
        home and broke the multi-tour chains the plan generator produces.

        latestStartTime and earliestEndTime stay undefined: they gate the
        lateArrival/earlyDeparture penalties, which are global scoring
        parameters this writer does not set.

        priority, scoringThisActivityAtAll and typicalDurationScoreComputation
        are written at their MATSim defaults rather than left implicit. The
        diagnosis above depends on typicalDurationScoreComputation being
        'relative' - that log form is what keeps marginal utility positive at
        every duration - and a value the config depends on should not be a
        default that could change under it.
        """
        typical = self.matsim_config.get('_survey_typical_durations') or {}
        if not typical:
            logger.debug(
                "No survey typical durations available yet; leaving activity "
                "params at MATSim defaults for this write"
            )
            return

        # MATSim matches an activity's type string exactly, so "Social" and
        # "social" are two different types: one of them ends up with no
        # activityParams and the run dies on the first agent that performs it.
        # Two spellings reaching here at once means an upstream purpose map
        # disagrees with BaseSurveyTrip's canonical names, which is worth
        # failing on rather than writing a config that aborts later.
        by_lower: Dict[str, List[str]] = {}
        for activity_type in typical:
            by_lower.setdefault(activity_type.lower(), []).append(activity_type)
        collisions = {k: v for k, v in by_lower.items() if len(v) > 1}
        if collisions:
            raise ValueError(
                "Activity types differing only by case were derived from the "
                f"survey: {collisions}. MATSim treats these as distinct types "
                "and will abort on whichever one has no activityParams. Fix "
                "the purpose mapping in the survey loader so it emits the "
                "canonical BaseSurveyTrip.ACT_* spelling."
            )

        def _hhmmss(total_seconds: int) -> str:
            hours, rem = divmod(int(total_seconds), 3600)
            mins, secs = divmod(rem, 60)
            return f"{hours:02d}:{mins:02d}:{secs:02d}"

        scoring = self.matsim_config.get('_survey_activity_params') or {}

        for activity_type, minutes in sorted(typical.items()):
            if minutes is None or minutes <= 0:
                logger.warning(
                    f"Skipping typicalDuration for '{activity_type}': "
                    f"non-positive value {minutes}"
                )
                continue
            params = {
                'typicalDuration': _hhmmss(round(float(minutes) * 60)),
                # Written explicitly, not left to MATSim's defaults: see the
                # note in this method's docstring.
                'typicalDurationScoreComputation': 'relative',
                'priority': '1.0',
                'scoringThisActivityAtAll': 'true',
            }

            window = scoring.get(activity_type) or {}
            opening = window.get('opening_hour')
            closing = window.get('closing_hour')
            if opening is not None and closing is not None:
                params['openingTime'] = _hhmmss(round(float(opening) * 3600))
                params['closingTime'] = _hhmmss(round(float(closing) * 3600))
            minimal = window.get('minimal_duration_minutes')
            if minimal is not None and float(minimal) > 0:
                params['minimalDuration'] = _hhmmss(round(float(minimal) * 60))

            self.add_activity_params(tree, activity_type, params)

        logger.info(
            "Activity typicalDuration from survey: "
            + ", ".join(f"{a}={m:.0f}min" for a, m in sorted(typical.items()))
        )
        if scoring:
            logger.info(
                "Activity scoring windows from survey: "
                + ", ".join(
                    f"{a}=" + "/".join(filter(None, [
                        (f"{v['opening_hour']:.2f}-{v['closing_hour']:.2f}h"
                         if 'opening_hour' in v else None),
                        (f"min{v['minimal_duration_minutes']:.0f}m"
                         if 'minimal_duration_minutes' in v else None),
                    ]))
                    for a, v in sorted(scoring.items())
                )
            )
        else:
            logger.info(
                "No survey activity scoring windows available; openingTime, "
                "closingTime and minimalDuration stay undefined"
            )

    def apply_version_settings(self, tree: ET.ElementTree) -> None:
        """Write config.xml settings that depend on matsim.version.

        1. PINNED_DEFAULTS: write the MATSim 2025.0 value of each default
           that changed in 2026.0, if the config does not set it. The module
           is created if it is missing (an empty module keeps all other
           MATSim defaults).
        2. VERSION_ONLY_PARAMS: remove a module or parameter that the selected
           version does not have, with a warning.
        """
        version = versions.get_version(self.matsim_config)
        root = tree.getroot()

        defaults = list(versions.PINNED_DEFAULTS)
        if self._param_value(tree, 'controller', 'mobsim') == 'hermes':
            defaults += list(versions.HERMES_VERSION_DEFAULTS.get(version, ()))
        for module_name, param_name, value in defaults:
            if self._param_value(tree, module_name, param_name) is not None:
                continue
            module = next((m for m in root.findall('module')
                           if m.get('name') == module_name), None)
            if module is None:
                module = ET.SubElement(root, 'module', name=module_name)
            # Params before parametersets, as MATSim writes them.
            new = ET.Element('param', name=param_name, value=value)
            first_set = next((i for i, c in enumerate(list(module))
                              if c.tag == 'parameterset'), None)
            if first_set is None:
                module.append(new)
            else:
                module.insert(first_set, new)

        for module in list(root.findall('module')):
            name = module.get('name')
            if not versions.param_allowed(version, name):
                logger.warning(f"Module '{name}' does not exist in {version}; removed from config.xml")
                root.remove(module)
                continue
            for p in list(module.findall('param')):
                if not versions.param_allowed(version, name, p.get('name')):
                    logger.warning(f"Parameter {name}.{p.get('name')} does not exist in "
                                   f"{version}; removed from config.xml")
                    module.remove(p)

    @staticmethod
    def _param_value(tree: ET.ElementTree, module_name: str, param_name: str) -> Optional[str]:
        """A module parameter's value in the tree, or None."""
        for module in tree.getroot().findall('module'):
            if module.get('name') == module_name:
                for p in module.findall('param'):
                    if p.get('name') == param_name:
                        return p.get('value')
        return None

    def _ensure_mode_params_for(self, scoring_params: ET.Element, leg_modes: set) -> None:
        """Add a modeParams block for every leg mode in plans.xml that has none.

        MATSim stops in iteration 0 with "no scoring parameters are defined:
        bike" when a plan has a leg mode with no modeParams (P5: modes.bike
        enabled). The block added here holds only the mode name, so MATSim
        uses its default scoring values for it, the same as the template's
        car/pt/walk blocks, whose values are all commented out.
        """
        declared = {
            p.find("param[@name='mode']").get('value')
            for p in scoring_params.findall("parameterset[@type='modeParams']")
            if p.find("param[@name='mode']") is not None
        }
        for mode in sorted(leg_modes - declared):
            block = ET.SubElement(scoring_params, 'parameterset', {'type': 'modeParams'})
            ET.SubElement(block, 'param', {'name': 'mode', 'value': mode})
            logger.warning(
                f"plans.xml has '{mode}' legs but config.xml had no modeParams for "
                f"'{mode}': added a block with MATSim's default scoring values. Set "
                f"scoring.modeParams.{mode}.* in configurable_params to calibrate it.")

    def verify_activity_params_cover_plans(
        self,
        tree: ET.ElementTree,
        plans_path: Path,
    ) -> None:
        """Fail if plans.xml performs an activity the config cannot score.

        MATSim aborts partway into the first iteration on an activity type it
        has no activityParams for, after the network and plans have already
        been read. The type strings are matched exactly, so a case difference
        ("Social" against "social") is enough. Reading the types out of
        plans.xml here turns that into an immediate, specific error.

        Skipped silently when plans.xml is not there yet: the pre-flight
        config write happens before plan generation.
        """
        if not plans_path.exists():
            return

        scoring_params = self._get_scoring_parameterset(tree)
        if scoring_params is None:
            return

        declared = {
            p.find("param[@name='activityType']").get('value')
            for p in scoring_params.findall("parameterset[@type='activityParams']")
            if p.find("param[@name='activityType']") is not None
        }

        # Stream the file: a full-population plans.xml runs to hundreds of MB,
        # and only the activity types and leg modes are needed.
        performed = set()
        leg_modes = set()
        try:
            for _, elem in ET.iterparse(plans_path, events=('end',)):
                if elem.tag == 'activity':
                    act_type = elem.get('type')
                    if act_type:
                        performed.add(act_type)
                elif elem.tag == 'leg':
                    mode = elem.get('mode')
                    if mode:
                        leg_modes.add(mode)
                if elem.tag == 'person':
                    elem.clear()
        except ET.ParseError as e:
            logger.warning(f"Could not scan {plans_path} for activity types: {e}")
            return

        self._ensure_mode_params_for(scoring_params, leg_modes)

        missing = performed - declared
        if missing:
            case_hints = {
                m: [d for d in declared if d.lower() == m.lower()]
                for m in sorted(missing)
            }
            hints = {m: v for m, v in case_hints.items() if v}
            raise ValueError(
                f"plans.xml performs activity types with no activityParams in "
                f"config.xml: {sorted(missing)}. MATSim would abort on the "
                f"first agent performing one. Declared: {sorted(declared)}."
                + (f" Case mismatch suspected: {hints}." if hints else "")
            )

        logger.info(
            f"Activity params cover all {len(performed)} activity types in "
            f"plans.xml: {sorted(performed)}"
        )

    def set_replanning_strategies(
        self,
        tree: ET.ElementTree,
        strategies: list,
        subpopulation: Optional[str] = None,
    ) -> None:
        """Replace the strategysettings for one subpopulation.

        A strategysettings block with no ``subpopulation`` param applies to
        every agent. That is the template's default and is correct while there
        is one population, but the moment a second subpopulation exists the
        untagged strategies still reach it — so introducing any subpopulation
        means naming ``default`` explicitly on the existing blocks. Callers do
        that by calling this method once per subpopulation.

        Args:
            tree: the config tree.
            strategies: [{'strategyName': str, 'weight': float}, ...].
            subpopulation: the subpopulation these apply to. None leaves the
                blocks untagged (whole-population behaviour).
        """
        root = tree.getroot()
        replanning = next(
            (m for m in root.findall('module') if m.get('name') == 'replanning'),
            None,
        )
        if replanning is None:
            logger.warning("replanning module missing — cannot set strategies")
            return

        # Drop the blocks this call owns, so repeated calls are idempotent and
        # a shrinking strategy list does not leave orphans behind.
        for ps in list(replanning.findall("parameterset[@type='strategysettings']")):
            sub_param = ps.find("param[@name='subpopulation']")
            existing_sub = sub_param.get('value') if sub_param is not None else None
            if existing_sub == subpopulation:
                replanning.remove(ps)

        for strategy in strategies:
            ps = ET.SubElement(replanning, 'parameterset',
                               {'type': 'strategysettings'})
            ET.SubElement(ps, 'param',
                          {'name': 'strategyName',
                           'value': str(strategy['strategyName'])})
            ET.SubElement(ps, 'param',
                          {'name': 'weight', 'value': str(strategy['weight'])})
            if subpopulation is not None:
                ET.SubElement(ps, 'param',
                              {'name': 'subpopulation', 'value': subpopulation})

        named = subpopulation or 'all agents'
        logger.info(
            f"Set replanning strategies for {named}: "
            + ', '.join(f"{s['strategyName']}={s['weight']}" for s in strategies)
        )

    def _read_replanning_strategies(self, tree: ET.ElementTree) -> list:
        """Return the untagged strategysettings currently in the tree."""
        root = tree.getroot()
        replanning = next(
            (m for m in root.findall('module') if m.get('name') == 'replanning'),
            None,
        )
        if replanning is None:
            return []

        strategies = []
        for ps in replanning.findall("parameterset[@type='strategysettings']"):
            if ps.find("param[@name='subpopulation']") is not None:
                continue
            name = ps.find("param[@name='strategyName']")
            weight = ps.find("param[@name='weight']")
            if name is None or weight is None:
                continue
            strategies.append({'strategyName': name.get('value'),
                               'weight': weight.get('value')})
        return strategies

    def _get_enabled_transit_modes(self) -> list:
        """Return list of enabled mode names that map to MATSim 'pt' (transit modes)."""
        modes_config = self.config.get('modes', {})
        transit_modes = []
        for mode_name, mode_cfg in modes_config.items():
            if not isinstance(mode_cfg, dict):
                continue
            if not mode_cfg.get('enabled', True):
                continue
            if mode_cfg.get('matsim_mode') == 'pt':
                transit_modes.append(mode_name)
        return transit_modes

    def _get_enabled_transit_matsim_modes(self) -> list:
        """Return deduplicated list of matsim_mode values for enabled transit modes.

        MATSim's ``transitModes`` parameter must list the mode strings that
        agents use in ``<leg mode="...">``.  Multiple config modes (bus, rail)
        may map to the same matsim_mode (``pt``), so we deduplicate.
        """
        modes_config = self.config.get('modes', {})
        seen = set()
        matsim_modes = []
        for mode_name, mode_cfg in modes_config.items():
            if not isinstance(mode_cfg, dict):
                continue
            if not mode_cfg.get('enabled', True):
                continue
            mm = mode_cfg.get('matsim_mode')
            if mm == 'pt' and mm not in seen:
                seen.add(mm)
                matsim_modes.append(mm)
        return matsim_modes

    def _enable_transit_module(self, tree: ET.ElementTree) -> None:
        """Add or enable the transit and transitRouter modules in the MATSim config.

        Called when matsim.transit_network is true. Sets ``transitModes`` to the
        MATSim mode strings that agents use in their legs (e.g. ``pt``), NOT
        the config mode names (e.g. ``bus``).

        If a region-specific config.xml (written by mode_share_estimator) already
        defines transit / transitRouter modules with calibrated values, those
        params are preserved — we only overwrite the ones we own
        (file paths, transitModes). Default-value modules are only synthesized
        when the loaded template has no transit/transitRouter block.
        """
        root = tree.getroot()

        # Check that at least one transit mode is enabled
        transit_mode_names = self._get_enabled_transit_modes()
        if not transit_mode_names:
            logger.warning("No enabled transit modes found, skipping transit module")
            return

        # transitModes must match what agents use in <leg mode="...">
        matsim_modes = self._get_enabled_transit_matsim_modes()
        transit_modes_str = ','.join(matsim_modes)

        def _set_param(module: ET.Element, name: str, value: str) -> None:
            for p in module.findall('param'):
                if p.get('name') == name:
                    p.set('value', value)
                    return
            ET.SubElement(module, 'param', name=name, value=value)

        # transit module: preserve existing if present (calibrated by estimator),
        # otherwise create from defaults. Always overwrite the params we own.
        transit = next(
            (m for m in root.findall('module') if m.get('name') == 'transit'),
            None,
        )
        if transit is None:
            transit = ET.SubElement(root, 'module', name='transit')
            transit_preserved = False
        else:
            transit_preserved = True
        _set_param(transit, 'useTransit', 'true')
        _set_param(transit, 'transitScheduleFile', 'transitSchedule.xml')
        _set_param(transit, 'vehiclesFile', 'transitVehicles.xml')
        _set_param(transit, 'transitModes', transit_modes_str)

        # transitRouter module: same policy. Defaults are only seeded when the
        # template has no transitRouter block at all; otherwise the region's
        # tuned values (extensionRadius, searchRadius, etc.) are kept.
        router = next(
            (m for m in root.findall('module') if m.get('name') == 'transitRouter'),
            None,
        )
        if router is None:
            router = ET.SubElement(root, 'module', name='transitRouter')
            for name, value in [
                ('additionalTransferTime', '0.0'),
                ('directWalkFactor', '1.0'),
                ('extensionRadius', '200.0'),
                ('maxBeelineWalkConnectionDistance', '100.0'),
                ('searchRadius', '1000.0'),
            ]:
                ET.SubElement(router, 'param', name=name, value=value)
            router_preserved = False
        else:
            router_preserved = True

        preserved_bits = []
        if transit_preserved:
            preserved_bits.append("transit")
        if router_preserved:
            preserved_bits.append("transitRouter")
        preserved_note = (
            f" (preserved existing params on: {', '.join(preserved_bits)})"
            if preserved_bits else ""
        )
        logger.info(f"Enabled transit module with transitModes={transit_modes_str} "
                    f"(from enabled modes: {transit_mode_names}){preserved_note}")

    # MATSim 25 routing defaults (read from a run's output_config.xml). When
    # the routing module is written, every default is written too, with
    # clearDefaultTeleportedModeParams=true, so the result does not depend on
    # how MATSim merges a file block with its defaults.
    MATSIM_DEFAULT_TELEPORTED = {
        'bike': {'beelineDistanceFactor': 1.3, 'teleportedModeSpeed': 4.166666666666667},
        'walk': {'beelineDistanceFactor': 1.3, 'teleportedModeSpeed': 0.8333333333333333},
        'non_network_walk': {'beelineDistanceFactor': 1.3, 'teleportedModeSpeed': 0.8333333333333333},
        'ride': {'beelineDistanceFactor': 1.3, 'teleportedModeFreespeedFactor': 1.0},
        'pt': {'beelineDistanceFactor': 1.3, 'teleportedModeFreespeedFactor': 2.0},
    }
    # Teleport values of the extra modes (models.mode_types.DEFAULT_EXTRA_MODES).
    # ride: car free-flow time of the network route (MATSim default).
    # school_bus: NHTS 2022 weekday school-bus trips, weighted median speed
    # 16.6 km/h on the reported distance (car School trips: 28.7 km/h).
    EXTRA_MODE_TELEPORT = {
        'ride': {'beeline_factor': 1.3, 'freespeed_factor': 1.0},
        'school_bus': {'beeline_factor': 1.3, 'speed_kmh': 16.6},
    }

    def configure_teleported_modes(self, tree: ET.ElementTree) -> None:
        """Routing and scoring for the teleported extra modes (ride, school_bus).

        A ride (car passenger) or school-bus leg moves the person but puts no
        vehicle on the network, so neither mode is in ``networkModes`` and
        neither is in ``subtourModeChoice.modes``: with the template's
        ``fromSpecifiedModesToSpecifiedModes`` a leg of such a mode keeps its
        mode in replanning. (With uncalibrated scoring, a teleported ride
        that never waits in a jam would beat car, and car traffic would
        collapse.) ``modes.<name>.teleport`` can set ``beeline_factor`` and
        ``speed_kmh`` or ``freespeed_factor``.
        """
        from models.mode_types import effective_modes_config
        modes = effective_modes_config(self.config)
        extra = {}
        for name, cfg in modes.items():
            if not isinstance(cfg, dict) or not cfg.get('enabled', True):
                continue
            mm = cfg.get('matsim_mode')
            if mm in self.EXTRA_MODE_TELEPORT:
                tp = dict(self.EXTRA_MODE_TELEPORT[mm])
                user_tp = cfg.get('teleport') or {}
                if 'speed_kmh' in user_tp:
                    tp.pop('freespeed_factor', None)
                if 'freespeed_factor' in user_tp:
                    tp.pop('speed_kmh', None)
                tp.update(user_tp)
                extra[mm] = tp
        if not extra:
            return

        def as_matsim(tp: Dict) -> Dict:
            out = {'beelineDistanceFactor': float(tp.get('beeline_factor', 1.3))}
            if tp.get('speed_kmh') is not None:
                out['teleportedModeSpeed'] = float(tp['speed_kmh']) / 3.6
            else:
                out['teleportedModeFreespeedFactor'] = float(tp.get('freespeed_factor', 1.0))
            return out

        root = tree.getroot()
        routing = next((m for m in root.findall('module') if m.get('name') == 'routing'), None)
        if routing is None:
            routing = ET.SubElement(root, 'module', name='routing')
            ET.SubElement(routing, 'param', name='clearDefaultTeleportedModeParams', value='true')
            wanted = {m: dict(v) for m, v in self.MATSIM_DEFAULT_TELEPORTED.items()}
        else:
            wanted = {}
        for mode, tp in extra.items():
            wanted[mode] = as_matsim(tp)
        existing = {
            ps.find("param[@name='mode']").get('value'): ps
            for ps in routing.findall("parameterset[@type='teleportedModeParameters']")
            if ps.find("param[@name='mode']") is not None
        }
        for mode, params in wanted.items():
            if mode in existing:
                routing.remove(existing[mode])
            ps = ET.SubElement(routing, 'parameterset', {'type': 'teleportedModeParameters'})
            ET.SubElement(ps, 'param', name='mode', value=mode)
            for k, v in params.items():
                ET.SubElement(ps, 'param', name=k, value=repr(float(v)))
        for mode in extra:
            logger.info(f"Teleported mode '{mode}': {wanted[mode]} (no vehicle on the network)")

        # Scoring: MATSim default values (calibrated values: todo item 3).
        scoring_params = self._get_scoring_parameterset(tree)
        if scoring_params is not None:
            declared = {
                p.find("param[@name='mode']").get('value')
                for p in scoring_params.findall("parameterset[@type='modeParams']")
                if p.find("param[@name='mode']") is not None
            }
            for mode in sorted(set(extra) - declared):
                block = ET.SubElement(scoring_params, 'parameterset', {'type': 'modeParams'})
                ET.SubElement(block, 'param', {'name': 'mode', 'value': mode})

        # Replanning must not switch legs to or from these modes.
        smc_modes = self._param_value(tree, 'subtourModeChoice', 'modes') or ''
        bad = sorted(set(extra) & {m.strip() for m in smc_modes.split(',')})
        if bad:
            logger.warning(f"subtourModeChoice.modes contains {bad}: agents can switch car legs "
                           f"to a teleported mode that never meets congestion. Remove them "
                           f"unless the scoring is calibrated (todo item 3).")

    def configure_freight(self, tree: ET.ElementTree, last_iteration: int) -> None:
        """Make the config safe for a freight subpopulation.

        Three things have to be true before a truck can move, and all three
        fail quietly or late if they are missing:

        1. ``freight_origin`` / ``freight_destination`` need activityParams, or
           MATSim aborts on an unscoreable activity.
        2. The template's strategies apply to the whole population, so a truck
           would be handed to SubtourModeChoice (which can turn it into a
           pedestrian) and TimeAllocationMutator (which retimes its departure,
           destroying the sampled profile). Freight gets ReRoute plus a
           selector only. Re-routing around congestion is the reason to
           simulate trucks at all; mode and time are not theirs to change.
        3. The existing strategies must be tagged ``default`` at the same time.
           An untagged block applies to every agent, so leaving them untagged
           would give freight both strategy sets.

        Events are also enabled when requested, because the freight-only link
        volumes that validation compares against truck counts can only be
        recovered from the events file — no other MATSim output distinguishes
        one vehicle from another.
        """
        freight_config = self.config.get('freight', {})
        if not freight_config.get('enabled', False):
            return

        subpopulation = freight_config.get('subpopulation', 'freight')

        for activity_type in ('freight_origin', 'freight_destination'):
            # A short typical duration and no opening/closing window: a freight
            # stop is not a scheduled activity, and a window would invite
            # scoring to reschedule it.
            self.add_activity_params(tree, activity_type, {
                'typicalDuration': '00:30:00',
                'scoringThisActivityAtAll': 'false',
            })

        # The passenger strategies stay **untagged**, and that is deliberate.
        #
        # The obvious move is to tag them `subpopulation="default"` to mirror
        # the freight block. It fails: MATSim resolves an agent's subpopulation
        # from a person attribute, and passenger persons carry no attributes at
        # all, so it reads `null` — not `"default"`. A `default`-tagged strategy
        # then matches nobody and the run dies at the first replanning step with
        # "No strategy found! ... Current subpopulation = null".
        #
        # An untagged block is MATSim's catch-all and does match null, so
        # leaving the passenger strategies alone is what actually works. Only
        # freight is tagged, because only freight persons are labelled.
        #
        # The alternative — writing a subpopulation attribute onto all ~58k
        # passenger persons — would also work, at the cost of a much larger
        # plans.xml for no behavioural gain.
        #
        # Found by running it: the config looked exactly like the design said
        # it should, and MATSim rejected it. See docs/freight/design.md §1.4.
        existing = self._read_replanning_strategies(tree)
        if not existing:
            logger.warning(
                "No untagged replanning strategies found. Passenger agents "
                "carry no subpopulation attribute, so they need an untagged "
                "block; without one MATSim aborts at the first replanning step."
            )

        self.set_replanning_strategies(
            tree,
            [{'strategyName': 'ChangeExpBeta', 'weight': 0.8},
             {'strategyName': 'ReRoute', 'weight': 0.2}],
            subpopulation=subpopulation,
        )

        if freight_config.get('require_events', True):
            # write_intermediate_output may already have set this; either way
            # the final iteration must emit events.
            self._set_or_add_parameter(tree, 'controller', 'writeEventsInterval',
                                       str(last_iteration))
            logger.info(
                f"Freight: writeEventsInterval = {last_iteration} so the final "
                f"iteration emits events (needed to isolate the truck stream)"
            )

        if freight_config.get('pce', {}).get('enabled', False):
            self._enable_vehicles_module(tree)

    def configure_external(self, tree: ET.ElementTree) -> None:
        """Activity types and strategies for the external subpopulation.

        External agents (models/external) cross the region boundary at fixed
        stations and times that come from data, so MATSim may re-route them
        but not change their mode or their times. Their activities are not
        scored: their utility outside the region is unknown.
        """
        ext = self.config.get('external', {})
        if not ext.get('enabled', False):
            return
        from models.external import ACTIVITY_TYPES
        for activity_type in ACTIVITY_TYPES:
            self.add_activity_params(tree, activity_type, {
                'typicalDuration': '01:00:00',
                'scoringThisActivityAtAll': 'false',
            })
        self.set_replanning_strategies(
            tree,
            [{'strategyName': 'ChangeExpBeta', 'weight': 0.8},
             {'strategyName': 'ReRoute', 'weight': 0.2}],
            subpopulation=ext.get('subpopulation', 'external'),
        )

    def _enable_vehicles_module(self, tree: ET.ElementTree) -> None:
        """Point MATSim at vehicles.xml and set the vehicles source.

        ``modeVehicleTypesFromVehiclesData`` reads one vehicle type per network
        mode, named after the mode, and honours an optional per-person
        ``vehicleTypes`` attribute that names a more specific type. That is what
        lets one ``car`` type cover the whole passenger population while freight
        persons override to a truck type.

        This is separate from ``transit.vehiclesFile``, which pt2matsim writes:
        MATSim reads the two through different parameters and they do not
        collide.

        **``vehiclesSource`` is a QSim parameter and must not be written to the
        hermes module.** Verified the hard way: MATSim 25 aborts at config-parse
        time with "Module hermes ... doesn't accept unknown parameters.
        Parameter vehiclesSource is not part of the valid parameters:
        [mainMode, stuckTime, flowCapacityFactor, storageCapacityFactor,
        endTime, useDeterministicPt]". ``HermesConfigGroup`` is a
        ``ReflectiveConfigGroup``, so an unknown parameter is a fatal error
        rather than a warning, and this run uses ``mobsim=hermes``.

        Hermes still applies PCE — ``ScenarioImporter`` reads
        ``getVehicleTypes()`` and builds ``flowCapacityPCEs`` /
        ``storageCapacityPCEs`` from it. It needs no source parameter because
        the types come from the scenario, which ``vehicles.vehiclesFile``
        above already populates.
        """
        root = tree.getroot()

        vehicles = next(
            (m for m in root.findall('module') if m.get('name') == 'vehicles'),
            None,
        )
        if vehicles is None:
            vehicles = ET.SubElement(root, 'module', name='vehicles')
        self._set_or_add_parameter(tree, 'vehicles', 'vehiclesFile', 'vehicles.xml')

        # QSim only. Hermes rejects this parameter outright (see the docstring)
        # and does not need it: it takes vehicle types from the scenario.
        if any(m.get('name') == 'qsim' for m in root.findall('module')):
            self._set_or_add_parameter(tree, 'qsim', 'vehiclesSource',
                                       VEHICLES_SOURCE)

        logger.info(
            f"Freight PCE enabled: vehicles.xml registered, "
            f"qsim vehiclesSource={VEHICLES_SOURCE} (hermes takes vehicle "
            f"types from the scenario and rejects the parameter)"
        )

    def generate_config(
        self,
        output_path: Path,
        experiment_path: Path,
        coordinate_system: str,
        mode: Optional[str] = None,
        custom_params: Optional[Dict] = None
    ) -> Path:
        """
        Generate customized config.xml for an experiment

        Args:
            output_path: Path where config.xml will be saved
            experiment_path: Path to experiment directory (for relative file paths)
            coordinate_system: EPSG code for coordinate system
            mode: Simulation mode ('basic', 'uber', etc.)
            custom_params: Dictionary of custom parameter overrides

        Returns:
            Path to generated config file
        """
        logger.info(f"Generating MATSim config for mode: {mode or 'default'}")

        # Load template
        tree = self.load_template(mode)

        # Get configurable parameters from main config
        configurable = self.matsim_config.get('configurable_params', {})

        # Update coordinate system
        coord_system = coordinate_system if configurable.get('coordinateSystem') == 'auto' else configurable.get('coordinateSystem')
        if coord_system:
            self.update_parameter(tree, 'global', 'coordinateSystem', coord_system)

        # Update last iteration
        last_iteration = configurable.get('lastIteration', 10)
        self.update_parameter(tree, 'controller', 'lastIteration', str(last_iteration))

        # Auto-set writeLinkStatsInterval to lastIteration (write stats only at final iteration)
        self.update_parameter(tree, 'linkStats', 'writeLinkStatsInterval', str(last_iteration))
        logger.info(f"Auto-set writeLinkStatsInterval = {last_iteration} (matches lastIteration)")

        # Per-iteration output is expensive and mostly unread. At 15-county
        # scale MATSim writes a 256 MB compressed plans file EVERY iteration
        # (~40 s each), plus trips/legs/activities tables and PNG histograms.
        # Only the final iteration is normally looked at, so by default write
        # the bulky artefacts once at the end. Measured: roughly 79% of an
        # iteration's wall time is replanning + output, not the traffic
        # simulation itself.
        #
        # Set matsim.write_intermediate_output = true to restore MATSim's
        # default of writing everything every iteration (useful when debugging
        # how plans evolve across iterations).
        write_intermediate = self.matsim_config.get('write_intermediate_output', False)
        if not write_intermediate:
            # These params may be absent or commented out in a template, in
            # which case MATSim silently defaults to writing every iteration.
            # Set them explicitly, creating them when missing, so the behaviour
            # does not depend on which template revision is deployed.
            for param in ('writePlansInterval', 'writeEventsInterval',
                          'writeSnapshotsInterval'):
                self._set_or_add_parameter(tree, 'controller', param,
                                           str(last_iteration))
            logger.info(
                f"Auto-set write*Interval = {last_iteration} (bulky per-iteration "
                f"output written only at the final iteration; set "
                f"matsim.write_intermediate_output=true to write every iteration)"
            )

        # Handle counts module based on counts config
        counts_config = self.config.get('counts', {})
        counts_enabled = counts_config.get('enabled', True)

        if counts_enabled:
            # Auto-set counts parameters
            # countsScaleFactor = 1 / flowCapacityFactor (to scale up simulated counts to real-world)
            # flowCapacityFactor reflects the true simulated-to-real traffic ratio,
            # which may differ from scaling_factor (population sample fraction)
            flow_capacity_factor = float(configurable.get('qsim.flowCapacityFactor', 0.1))
            counts_scale_factor = 1.0 / flow_capacity_factor if flow_capacity_factor > 0 else 10.0
            self.update_parameter(tree, 'counts', 'countsScaleFactor', str(counts_scale_factor))
            logger.info(f"Auto-set counts.countsScaleFactor = {counts_scale_factor} (1/{flow_capacity_factor} flowCapacityFactor)")

            # writeCountsInterval = lastIteration (write counts comparison only at final iteration)
            self.update_parameter(tree, 'counts', 'writeCountsInterval', str(last_iteration))
            logger.info(f"Auto-set counts.writeCountsInterval = {last_iteration} (matches lastIteration)")

            # averageCountsOverIterations defaults to lastIteration
            self.update_parameter(tree, 'counts', 'averageCountsOverIterations', str(last_iteration))
        else:
            # Remove counts module entirely when counts generation is disabled
            # MATSim will fail if counts module is present but counts.xml doesn't exist
            root = tree.getroot()
            for module in root.findall('module'):
                if module.get('name') == 'counts':
                    root.remove(module)
                    logger.info("Removed counts module from config (counts.enabled = false)")
                    break

        # Update output directory (relative to experiment path)
        output_dir = configurable.get('outputDirectory', 'output')
        self.update_parameter(tree, 'controller', 'outputDirectory', output_dir)

        # Apply all configurable_params that use module.parameter format.
        # Special-case the scoring module because its mode-specific params live
        # in nested parametersets that update_parameter cannot address:
        #   scoring.modeParams.<mode>.<param>   -> update_mode_param
        #   scoring.<param>                     -> update_scoring_param
        # All other keys continue to use the flat module.parameter format.
        for param_key, value in configurable.items():
            if '.' not in param_key or param_key in ['coordinateSystem', 'lastIteration', 'outputDirectory']:
                continue
            # Skip estimator-generated annotation keys (demand_estimator stores
            # rationale strings next to recommended values using the
            # `_estimator_<leaf>` convention).
            if param_key.startswith('_estimator_') or param_key.startswith('_info'):
                continue
            # Skip help/annotation keys written next to a value to document it
            # for operators. These name no MATSim parameter, so writing them
            # through would fail the strict template check in update_parameter.
            if param_key.startswith('_') or param_key.endswith('_help'):
                continue
            parts = param_key.split('.')
            if parts[0] == 'scoring' and len(parts) >= 4 and parts[1] == 'modeParams':
                # scoring.modeParams.<mode>.<param>  (param may itself contain dots)
                mode = parts[2]
                inner_param = '.'.join(parts[3:])
                self.update_mode_param(tree, mode, inner_param, _xml_value(value))
            elif parts[0] == 'scoring' and len(parts) == 2:
                # scoring.<top-level scoringParameters param>, e.g. scoring.waitingPt
                self.update_scoring_param(tree, parts[1], _xml_value(value))
            else:
                module, param = param_key.split('.', 1)
                # Create the param when the module exists but does not list it.
                # MATSim applies its own default for anything the config omits,
                # so a base template should not have to enumerate every
                # parameter a region might want to set -- listing them all
                # would bake one experiment's values into the shared template.
                # An unknown MODULE is still a hard error: that is what catches
                # a typo, which is the case update_parameter was guarding.
                self._require_module(tree, module, param_key)
                self._set_or_add_parameter(tree, module, param, _xml_value(value))
                logger.info(f"Applied configurable param: {module}.{param} = {value}")
                # Capacity factors must be kept in sync between qsim and hermes
                # because mobsim=hermes reads its own module, not qsim.
                if module == 'qsim' and param in ('flowCapacityFactor', 'storageCapacityFactor'):
                    self._set_or_add_parameter(tree, 'hermes', param, _xml_value(value))
                    logger.info(f"Mirrored qsim.{param} -> hermes.{param} = {value}")

        # Apply custom parameters if provided (these override configurable_params)
        if custom_params:
            for module_param, value in custom_params.items():
                if '.' not in module_param:
                    continue
                # Skip estimator-generated annotation keys. These mirror the
                # filter in the configurable_params loop above; without it,
                # the strict update_parameter raises KeyError on the bogus
                # "_estimator_<leaf>" module names that demand_estimator and
                # mode_share_estimator attach as reason strings.
                if module_param.startswith('_estimator_') or module_param.startswith('_info'):
                    continue
                # Same annotation guard as the configurable_params loop above.
                # Without it a documentation key such as "_qsim.stuckTime_help"
                # splits into the bogus module "_qsim" and aborts the run.
                if module_param.startswith('_') or module_param.endswith('_help'):
                    continue
                parts = module_param.split('.')
                if parts[0] == 'scoring' and len(parts) >= 4 and parts[1] == 'modeParams':
                    self.update_mode_param(tree, parts[2], '.'.join(parts[3:]), _xml_value(value))
                elif parts[0] == 'scoring' and len(parts) == 2:
                    self.update_scoring_param(tree, parts[1], _xml_value(value))
                else:
                    module, param = module_param.split('.', 1)
                    self._require_module(tree, module, module_param)
                    self._set_or_add_parameter(tree, module, param, _xml_value(value))
                    if module == 'qsim' and param in ('flowCapacityFactor', 'storageCapacityFactor'):
                        self._set_or_add_parameter(tree, 'hermes', param, _xml_value(value))
                        logger.info(f"Mirrored qsim.{param} -> hermes.{param} = {value}")

        # eventsManager.oneThreadPerHandler: apply_version_settings sets it to
        # true for matsim_2026 + hermes (versions.HERMES_VERSION_DEFAULTS).
        # It is NOT set for matsim_25: on Madison it crashed MATSim 2025.0 in
        # iteration 9. Cause: a MATSim 2025.0 bug (fixed in 2026.0 by PR
        # #3936) adds the LegHistogram handler once more in each iteration;
        # with one thread per handler, these copies change one TreeMap from
        # many threads. A config can still set it, at its own risk.
        if (self._param_value(tree, 'eventsManager', 'oneThreadPerHandler') == 'true'
                and versions.get_version(self.matsim_config) == 'matsim_25'):
            logger.warning(
                "eventsManager.oneThreadPerHandler = true with matsim_25 (MATSim 2025.0): "
                "MATSim can crash in LegHistogram (thread race, seen 2026-11-25). "
                "Workaround: also set controller.legHistogramInterval = 0, or use "
                "matsim.version = 'matsim_2026'.")

        # Ensure file paths are relative (network.xml, plans.xml are in same dir as config)
        self.update_parameter(tree, 'network', 'inputNetworkFile', 'network.xml')
        self.update_parameter(tree, 'plans', 'inputPlansFile', 'plans.xml')

        # Enable transit module when transit_network is true
        if self.matsim_config.get('transit_network', False):
            self._enable_transit_module(tree)

        # Car passengers (ride) and school buses: teleported, off the network.
        self.configure_teleported_modes(tree)

        # Survey-derived activity durations, before freight: freight registers
        # its own activity types and must not have them overwritten by a
        # passenger-survey value.
        self.apply_survey_activity_params(tree)

        # Freight last, so it sees the final strategy list and iteration count.
        # It reads the strategies the template plus configurable_params left in
        # place, and re-tags them, which only works once they are settled.
        self.configure_freight(tree, last_iteration)
        self.configure_external(tree)

        # After every activity type has been registered (survey + freight),
        # check the config can actually score the plans it will be run with.
        self.verify_activity_params_cover_plans(
            tree, experiment_path / 'plans.xml')

        # MATSim version differences (matsim/versions.py): pin the defaults
        # that changed in 2026.0, and remove parameters that the selected
        # version does not know (MATSim stops on an unknown parameter).
        self.apply_version_settings(tree)

        # Save to file
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Write XML with proper formatting and DOCTYPE
        # Pretty print the tree first
        ET.indent(tree, space="    ")  # 4-space indent to match original templates

        # Use ElementTree's built-in write with XML declaration
        tree.write(
            output_path,
            encoding='unicode',
            xml_declaration=True,
            method='xml'
        )

        # Now add DOCTYPE after XML declaration
        with open(output_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Insert DOCTYPE after XML declaration
        lines = content.split('\n')
        if lines[0].startswith('<?xml'):
            # Add DOCTYPE after XML declaration
            lines.insert(1, '<!DOCTYPE config SYSTEM "http://www.matsim.org/files/dtd/config_v2.dtd">')
            content = '\n'.join(lines)

            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)

        logger.info(f"Config saved to: {output_path}")
        return output_path

    def validate_config(self, config_path: Path) -> bool:
        """
        Validate that required files referenced in config exist

        Args:
            config_path: Path to config.xml file

        Returns:
            True if valid, False otherwise
        """
        tree = ET.parse(config_path)
        root = tree.getroot()

        config_dir = config_path.parent
        required_files = []

        # Check network file
        for module in root.findall('module'):
            if module.get('name') == 'network':
                for param in module.findall('param'):
                    if param.get('name') == 'inputNetworkFile':
                        network_file = config_dir / param.get('value')
                        required_files.append(('network.xml', network_file))

            if module.get('name') == 'plans':
                for param in module.findall('param'):
                    if param.get('name') == 'inputPlansFile':
                        plans_file = config_dir / param.get('value')
                        required_files.append(('plans.xml', plans_file))

            if module.get('name') == 'transit':
                for param in module.findall('param'):
                    if param.get('name') == 'useTransit' and param.get('value') == 'true':
                        # Check for transit files
                        for transit_param in module.findall('param'):
                            if transit_param.get('name') in ['transitScheduleFile', 'vehiclesFile']:
                                transit_file = config_dir / transit_param.get('value')
                                required_files.append((transit_param.get('name'), transit_file))

            # The freight vehicles file, when PCE is on. Distinct from the
            # transit one above: MATSim reads them through different modules.
            # Without this check a missing file surfaces as a MATSim startup
            # crash after the expensive steps have already run.
            if module.get('name') == 'vehicles':
                for param in module.findall('param'):
                    if param.get('name') == 'vehiclesFile':
                        required_files.append(
                            ('vehicles.xml', config_dir / param.get('value')))

        # Validate files exist
        all_valid = True
        for file_type, file_path in required_files:
            if not file_path.exists():
                logger.error(f"Required file missing: {file_type} at {file_path}")
                all_valid = False
            else:
                logger.info(f"Found {file_type}: {file_path}")

        return all_valid
