# SPDX-License-Identifier: GPL-3.0-or-later
"""External passenger traffic (E-I, I-E and through trips).

See models/external/generator.py for the method.
"""

from models.external.generator import (ACTIVITY_TYPES, ExternalConfigError,
                                       generate_external_plans)

__all__ = ['ACTIVITY_TYPES', 'ExternalConfigError', 'generate_external_plans']
