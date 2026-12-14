# content/mypy_enable.py
#
#


from IPython import get_ipython
import micropip

CELL_HISTORY = {}


async def enable():
  await micropip.install("mypy")
  import mypy.api

  def check_cell_types(info):
    code = info.raw_cell
    if not code.strip() or code.lstrip().startswith(("%", "!")):
      return

    cell_key = getattr(info, "cell_id", None) or id(info)
    CELL_HISTORY[cell_key] = code

    combined_lines = []
    current_start = 1
    for key, src in CELL_HISTORY.items():
      lines = src.splitlines()
      if key == cell_key:
        current_start = len(combined_lines) + 1
      combined_lines.extend(lines)
    current_end = len(combined_lines)

    combined_code = "\n".join(combined_lines)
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
  print("Cross-cell static type checking enabled.")
