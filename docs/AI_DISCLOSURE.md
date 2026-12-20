# AI-assistance disclosure

The project brief states: *"AI-assisted work must be disclosed."* This file is that disclosure.

**Tool used:** Claude (Anthropic), a general-purpose AI assistant, through a chat interface.

**What it was used for:**
- drafting the Python source code (the `dip/` package, the experiment scripts, the CLI and the GUI);
- drafting the technical report text, this documentation and the defence-preparation notes;
- suggesting the experimental design (metrics, parameter ranges, split strategy).
- reviewing the repository against the brief and fixing reproducibility issues (Claude Code).

**What was NOT done with AI:**
- no pre-trained AI or deep-learning model is used anywhere in the image processing;
  every algorithm is a classical DIP technique from the course;
- no result was typed in by hand: every number in the report is produced by the scripts
  (`python scripts/run_all.py` regenerates all of them).

**Student responsibility.** The students have read, run and checked all code and
results, and are responsible for them. They can reproduce, explain and modify
every part independently, as the brief requires.

