import anthropic
from src.utils import load_pl_reserved, load_example_strategy, load_filters, load_logger_template, extract_pl_code

SYSTEM = """Ты — кодер. Пишешь стратегии на PowerLanguage для MultiCharts. Язык — русский.

Правила: без комментариев, все параметры — inputs, Inputs перед Variables, теги EN_L/EN_S/EOD_L/EOD_S.

Обязательно:
1. Торговое окно: Time >= 830 and Time <= 1430 (захардкожено)
2. TradeToday: сброс при Date<>Date[1], проверка при входе, установка при ордере
3. Размер: 1 contracts всегда
4. SetStopLoss(sl); SetProfitTarget(sl*mult); — в конце файла
5. EOD: Sell("EOD_L")/BuyToCover("EOD_S") при Time>=1455; SetExitOnClose последним

Защитные паттерны:
- НИКОГДА MarketPosition[1] или MarketPosition[N]
- XAverage/ParabolicSAR/ADX — безусловно вне if
- НЕ ставь Buy stop и SellShort stop одновременно — используй if/else if с Close
- for i = 0 to N begin...end (без do)
- BarsSinceEntry только при MarketPosition<>0

Выход: только готовый PL-код, без пояснений и markdown."""

class CoderAgent:
    def __init__(self, api_key=None):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.pl_reserved = load_pl_reserved()
        self.example = load_example_strategy()
        self.filters = load_filters()

    def generate(self, specification, instrument, previous_code=None, errors=None):
        print(f"\n{'='*50}\nCODER: {'Fixing errors' if errors else 'Generating'}...\n{'='*50}")
        if errors and previous_code:
            msg = f"Исправь ошибки:\n{errors}\n\nПредыдущий код:\n{previous_code}\n\nЗадание:\n{specification}\n\nИнструмент: {instrument}\n\nСправочники:\n{self.pl_reserved}\n\nЭталон:\n{self.example}"
        else:
            msg = f"Задание:\n{specification}\n\nИнструмент: {instrument}\n\nСправочники:\n{self.pl_reserved}\n\nЭталон:\n{self.example}\n\nФильтры:\n{self.filters}"
        r = self.client.messages.create(model="claude-sonnet-4-6", max_tokens=3000, system=SYSTEM, messages=[{"role":"user","content":msg}])
        code = extract_pl_code(r.content[0].text)
        print(f"Generated {len(code.splitlines())} lines")
        return {"code": code, "raw_response": r.content[0].text}

    def add_logger(self, strategy_code, instrument):
        print(f"\n{'='*50}\nCODER: Adding logger...\n{'='*50}")
        template = load_logger_template()
        msg = f"Добавь CSV-логгер к стратегии.\n\nСТРАТЕГИЯ:\n{strategy_code}\n\nШАБЛОН:\n{template}\n\nИнструмент: {instrument}\n\nПравила: не трогай логику, добавь ExportPath, все переменные с i_, i_EODFlag=true перед EOD, логгер ПОСЛЕ стратегии, i_PrevMP=MarketPosition последним, замапь Val1-Val4 на реальные inputs."
        r = self.client.messages.create(model="claude-sonnet-4-6", max_tokens=4000, system=SYSTEM, messages=[{"role":"user","content":msg}])
        code = extract_pl_code(r.content[0].text)
        print(f"Logger added: {len(code.splitlines())} lines")
        return {"code": code, "raw_response": r.content[0].text}
