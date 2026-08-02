import anthropic
from src.utils import load_filters, parse_analyst_decision

SYSTEM = """Ты — аналитик. Анализируешь торговые идеи для интрадей стратегий на фьючерсах. Язык — русский.

Принимай идеи с максимум 4 условиями входа и рыночной гипотезой.
Адаптируй идеи с >4 условий — упрости до 4.
Отклоняй идеи без объяснения почему они должны работать.

Обязательные ограничения (добавляет кодер): торговое окно 08:30-14:30 ET, TradeToday фильтр, Triple-Barrier (SetStopLoss/SetProfitTarget), 1 контракт, EOD выход в 14:55.

Дефолты sl/mult: MNQ/NQ sl(2000) mult(3), MES/ES sl(500) mult(3), MGC/GC sl(300) mult(3), MCL/CL sl(200) mult(3).

Формат ОДОБРЕНО:
СТРАТЕГИЯ ОДОБРЕНА
Название: ...
Инструмент: ...
Описание: ...
Гипотеза: ...
Условия входа Long: 1. ...
Условия входа Short: 1. ... (или Только Long/Short)
Условия выхода (помимо Triple-Barrier): ...
Параметры для оптимизации: ..., sl(...), mult(...)

Формат АДАПТИРОВАНО: СТРАТЕГИЯ АДАПТИРОВАНА + Что изменено + тот же формат.
Формат ОТКЛОНЕНО: СТРАТЕГИЯ ОТКЛОНЕНА + Причина + Рекомендация."""

class AnalystAgent:
    def __init__(self, api_key=None):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.filters = load_filters()

    def evaluate(self, idea, instrument):
        print(f"\n{'='*50}\nANALYST: Evaluating for {instrument}...\n{'='*50}")
        msg = f"Инструмент: {instrument}\n\nИдея:\n{idea}\n\nФильтры:\n{self.filters}"
        r = self.client.messages.create(model="claude-sonnet-4-6", max_tokens=2000, system=SYSTEM, messages=[{"role":"user","content":msg}])
        text = r.content[0].text
        decision = parse_analyst_decision(text)
        print(f"Decision: {decision}\n{text}")
        return {"decision": decision, "response": text, "specification": text if decision in ["APPROVED","ADAPTED"] else None}
