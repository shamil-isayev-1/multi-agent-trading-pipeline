from pathlib import Path

AGENT_DOCS_DIR = Path(__file__).parent.parent / "agent_docs"

def load_file(filename):
    path = AGENT_DOCS_DIR / filename
    if not path.exists():
        return f"[File {filename} not found]"
    return path.read_text(encoding="utf-8")

def load_filters(): return load_file("filters.md")
def load_pl_reserved(): return load_file("pl_reserved.md")
def load_example_strategy(): return load_file("example_strategy.txt")
def load_logger_template(): return load_file("PipelineTradeLogger_v5.txt")

def save_output(filename, content):
    output_dir = Path(__file__).parent.parent / "output"
    output_dir.mkdir(exist_ok=True)
    path = output_dir / filename
    path.write_text(content, encoding="utf-8")
    return path

def extract_pl_code(text):
    lines = text.strip().split("\n")
    clean_lines = []
    in_block = False
    for line in lines:
        if line.strip().startswith("```"):
            in_block = not in_block
            continue
        clean_lines.append(line)
    return "\n".join(clean_lines).strip()

def parse_analyst_decision(response):
    upper = response.upper()
    if "СТРАТЕГИЯ ОДОБРЕНА" in upper: return "APPROVED"
    elif "СТРАТЕГИЯ АДАПТИРОВАНА" in upper: return "ADAPTED"
    elif "СТРАТЕГИЯ ОТКЛОНЕНА" in upper: return "REJECTED"
    return "UNKNOWN"

def parse_reviewer_decision(response):
    upper = response.upper()
    if "ПРОВЕРКА ПРОЙДЕНА" in upper: return "PASSED"
    elif "ОШИБКИ НАЙДЕНЫ" in upper: return "ERRORS"
    return "UNKNOWN"
