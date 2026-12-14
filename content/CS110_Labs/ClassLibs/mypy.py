# mypy.py
#
# Enable 'mypy' static type checking in Jupyter notebooks.
#
# @author: Google Gemini 12/13/26
#
# To enable static type checking, user must put into a separate cell
# at the top of their notebook:
#    from PATH.TO.mypy import mypy_enable
#    await mypy_enable()


import ast
from IPython import get_ipython
import micropip


# Store code from all cells.
CELL_HISTORY = []


def _defined_names(code: str) -> set[str]:
  """Extract top-level function and class names defined in a cell."""
  try:
    tree = ast.parse(code)
  except SyntaxError:
    return set()
  return {
      node.name
      for node in tree.body
      if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
  }


async def mypy_enable():
  await micropip.install(
      ["mypy", "typing_extensions", "mypy_extensions", "pathspec"]
  )
  import mypy.api

  def check_cell_types(info):
    code = info.raw_cell
    if not code.strip() or code.lstrip().startswith(("%", "!")):
      return

    # Remove exact duplicate or earlier cell defining the
    # same function/class.
    new_defs = _defined_names(code)
    global CELL_HISTORY
    CELL_HISTORY = [
        src
        for src in CELL_HISTORY
        if src != code and not (new_defs and new_defs & _defined_names(src))
    ]
    CELL_HISTORY.append(code)

    # Current cell is always at the end of CELL_HISTORY
    prior_lines = "\n".join(CELL_HISTORY[:-1]).splitlines()
    current_start = len(prior_lines) + 1
    current_end = current_start + len(code.splitlines()) - 1

    combined_code = "\n".join(CELL_HISTORY)
    stdout, stderr, exit_code = mypy.api.run([
        "--ignore-missing-imports",
        "--no-color-output",
        "--show-error-codes",
        "--allow-redefinition",
        "-c",
        combined_code,
    ])

    if exit_code != 0 and stdout:
      relevant_errors = []
      for line in stdout.splitlines():
        if line.startswith("<string>:"):
          parts = line.split(":", 2)
          if len(parts) == 3 and parts[1].isdigit():
            global_line = int(parts[1])
            if current_start <= global_line <= current_end:
              local_line = global_line - current_start + 1
              relevant_errors.append(f"Line {local_line}:{parts[2]}")

      if relevant_errors:
        print("⚠️ Type Check Error:\n" + "\n".join(relevant_errors))

  ip = get_ipython()
  if ip is None:
    return
  ip.events.callbacks["pre_run_cell"] = [
      cb
      for cb in ip.events.callbacks["pre_run_cell"]
      if getattr(cb, "__name__", "") != "check_cell_types"
  ]
  ip.events.register("pre_run_cell", check_cell_types)
  print("Static type checking enabled.")
