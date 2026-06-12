# Module artifact adapters

v0.6 standardizes durable module outputs under:

```text
artifacts/<module_slug>/
```

Every launched module receives these environment variables:

```text
OAIS_ARTIFACTS_DIR
OAIS_MODULE_ARTIFACTS_DIR
OAIS_MODULE_SLUG
```

## Preferred integration

At the end of a module run, write the final answer/report with:

```python
from pathlib import Path
import os

out_dir = Path(os.environ["OAIS_MODULE_ARTIFACTS_DIR"])
out_dir.mkdir(parents=True, exist_ok=True)
(out_dir / "my-result.md").write_text(final_report, encoding="utf-8")
```

## Wrapper/CLI integration

If modifying upstream code is undesirable, pipe/copy the output into:

```bash
python scripts/write_artifact.py <module_slug> --title "My result" --content-file result.md
```

or:

```bash
some_command | python scripts/write_artifact.py <module_slug> --title "My result"
```
