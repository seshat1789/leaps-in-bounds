"""Run the unchanged signed extension census with the unrestricted parent selection.

The sibling census reads and writes relative to its script directory. Stage it
here so all generated data stay separate from the small-flat replay.
"""
from pathlib import Path
import shutil,subprocess
here=Path(__file__).resolve().parent
script=here/'census.cjs'
shutil.copyfile(here.parent/'abstract/census.cjs',script)
subprocess.run(['node',script],check=True)
