"""Run from the checkout without installation or downloads."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1].joinpath("src")))
from corecompass.atomstemchar4 import AtomStemChar4

documents = {
    "a": "Microscopes reveal cell structure.",
    "b": "Observatories detect distant galaxies.",
    "c": "A compass points north.",
}
index = AtomStemChar4(documents)
print(index.rank("Which observatory detects a galaxy?", k=1))
