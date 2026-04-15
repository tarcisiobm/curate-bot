from filters.models.moondream import Moondream
from filters.models.openclip import OpenCLIP
from filters.models.siglip import SigLIP

MODELS = {
    "siglip2": SigLIP(),
    "openclip": OpenCLIP(),
    "moondream": Moondream(),
}
