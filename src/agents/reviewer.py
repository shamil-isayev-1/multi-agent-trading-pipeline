import anthropic
from src.utils import load_pl_reserved, load_example_strategy, parse_reviewer_decision

SYSTEM = """Ты — ревьюер. Проверяешь PL-код на корректность. Язык — русский.

Проверяй:
СИНТАКСИС: begin...end закрыты, операторы с ;, НЕТ MarketPosition[1]/MarketPosition[N], рекурсивные функции (XAverage/ParabolicSAR/ADX) вне if, НЕТ одновременных Buy stop и SellShort stop, for без do.

ЛОГИКА: все условия из задания реализованы, дневные переменные сбрасываются через Date<>Date[1], нет look-ahead bias, BarsSinceEntry только при MarketPosition<>0.

ИНТРАДЕЙ (обязательно): Time>=830 and Time<=1430 захардкожено, TradeToday сброс/проверка/установка, 1 contracts везде, SetStopLoss(sl) и SetProfitTarget(sl*mult) безусловно, EOD при Time>=1455, SetExitOnClose в конце, теги EN_L/EN_S/EOD_L/EOD_S.

СТАНДАРТЫ: все параметры inputs, нет комментариев, максимум 4 условия входа.

Формат ошибок:
ОШИБКИ НАЙДЕНЫ
1. [тип] — [описание] — [фрагмент]
Рекомендации: ...

Формат успеха:
ПРОВЕРКА ПРОЙДЕНА
Стратегия: ...
Инструмент: ...
Условий входа: ...
Направление: ...
SL/TP: SetStopLoss(sl=...), SetProfitTarget(sl*mult=...)
Параметры: ..."""

class ReviewerAgent:
    def __init__(self, api_key=None):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.pl_reserved = load_pl_reserved()
        self.example = load_example_strategy()

    def review(self, code, specification, instrument):
        print(f"\n{'='*50}\nREVIEWER: Validating...\n{'='*50}")
        msg = f"Проверь код:\n{code}\n\nЗадание:\n{specification}\n\nИнструмент: {instrument}\n\nСправочники:\n{self.pl_reserved}"
        r = self.client.messages.create(model="claude-sonnet-4-6", max_tokens=2000, system=SYSTEM, messages=[{"role":"user","content":msg}])
        text = r.content[0].text
        decision = parse_reviewer_decision(text)
        print(f"Result: {decision}")
        if decision == "ERRORS": print(text)
        return {"decision": decision, "errors": text if decision=="ERRORS" else None, "response": text}

    def review_logger(self, code, original_code):
        print(f"\n{'='*50}\nREVIEWER: Validating logger...\n{'='*50}")
        msg = f"Проверь стратегию с логгером.\n\nКОД С ЛОГГЕРОМ:\n{code}\n\nОРИГИНАЛ:\n{original_code}\n\nПроверь: логика не изменена, все i_ переменные, i_EODFlag перед EOD, логгер после стратегии, i_PrevMP=MarketPosition последним, 13 полей в FileAppend, Val1-Val4 реальные inputs, NewLine в конце.\n\nФормат успеха: ЛОГГЕР ПРОВЕРЕН\nФормат ошибок: ОШИБКИ ЛОГГЕРА"
        r = self.client.messages.create(model="claude-sonnet-4-6", max_tokens=2000, system=SYSTEM, messages=[{"role":"user","content":msg}])
        text = r.content[0].text
        decision = "PASSED" if "ЛОГГЕР ПРОВЕРЕН" in text.upper() else "ERRORS"
        return {"decision": decision, "errors": text if decision=="ERRORS" else None, "response": text}
