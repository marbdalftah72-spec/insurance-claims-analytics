"""Insurance Claims Analytics - stdlib-only claims platform."""
from .api import InsuranceClaimsAPI
from .config import Settings
from .errors import ClaimsError, ValidationError, NotFoundError, CoverageError, InvalidTransitionError
from .models import Claim, Policy, Policyholder, Payment, Adjuster, ClaimStatus, ClaimType, Severity
from .storage import Repository

__version__="1.0.0"
__all__=["InsuranceClaimsAPI","Settings","Repository","Claim","Policy","Policyholder","Payment",
         "Adjuster","ClaimStatus","ClaimType","Severity","ClaimsError","ValidationError",
         "NotFoundError","CoverageError","InvalidTransitionError","__version__"]
