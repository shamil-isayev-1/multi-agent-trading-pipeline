# Зарезервированные слова и функции PowerLanguage

## Правило

Все зарезервированные слова и встроенные функции PowerLanguage используются ТОЛЬКО по назначению.
Никогда не назначай их как имена Inputs или Variables.

## Полный справочник

Полный список функций и зарезервированных слов находится в:
`agent_docs/PowerLanguage_Keyword_Reference.pdf`

Если не уверен, является ли слово зарезервированным — проверь в этом файле перед использованием.

## Часто допускаемые ошибки

Не используй как имена переменных:
- Слова данных бара: Open, High, Low, Close, Volume, Time, Date, Range, BarInterval, CurrentBar, BarStatus
- Слова позиции: MarketPosition, EntryPrice, BarsSinceEntry, BarsSinceExit, MaxEntries, MaxPositionProfit, MaxPositionLoss, OpenPositionProfit, PositionProfit, CurrentContracts, CurrentEntries, AvgEntryPrice
- Checked-варианты: MarketPosition_Checked, EntryPrice_Checked, BarsSinceEntry_Checked, BarsSinceExit_Checked, MaxPositionProfit_Checked, MaxPositionLoss_Checked
- Слова ордеров: Buy, Sell, SellShort, BuyToCover, Contracts, Shares, Share, Contract
- Логические слова: True, False, And, Or, Not
- Управление потоком: If, Then, Else, Begin, End, For, While, To, DownTo, Once, Switch, Case, Default, Break
- Зарезервированные переменные: Value1-Value99, Condition1-Condition99
- Типы данных: Inputs, Variables, Arrays, Vars, Bool, Byte, Int, Double, String
- PL-специфичные: IntraBarOrderGeneration, IntraBarPersist, AllowSendOrdersAlways, RecalcLastBarAfter

## Часто используемые встроенные функции

Не используй как имена переменных. Вызывай только по назначению:

### Индикаторы
- Average(Price, Length) — простая скользящая средняя
- XAverage(Price, Length) — экспоненциальная скользящая средняя
- RSI(Price, Length) — индекс относительной силы
- ADX(Length) — средний направленный индекс
- Momentum(Price, Length) — моментум
- Volatility(Length) — историческая волатильность
- BollingerBand(Price, Length, NumDevs) — полосы Боллинджера
- CCI(Length) — Commodity Channel Index
- Stochastic(Length) — стохастик
- MACD(Price, FastLen, SlowLen) — MACD
- AvgTrueRange(Length) — средний истинный диапазон (ATR)
- TrueRange — истинный диапазон текущего бара

### Математика и логика
- Highest(Price, Length) — максимум за N баров
- Lowest(Price, Length) — минимум за N баров
- AbsValue(Value) — абсолютное значение
- MaxList(V1, V2, ...) — максимум из списка
- MinList(V1, V2, ...) — минимум из списка
- SquareRoot(Value) — квадратный корень
- Round(Value, Decimals) — округление
- Mod(Value, Divisor) — остаток от деления
- IntPortion(Value) — целая часть
- Ceiling(Value) — округление вверх
- AvgList(V1, V2, ...) — среднее из списка

### Данные и время
- BigPointValue — долларовая стоимость полного пункта инструмента
- BarNumber — номер текущего бара
- DayOfWeek(Date) — день недели
- TimeToMinutes(Time) — время в минутах от полуночи
- MinutesToTime(Minutes) — минуты обратно во время
- ComputerDateTime — текущее время компьютера

### Управление позицией
- SetStopLoss(Amount) — стоп-лосс в валюте
- SetStopLoss_pt(Points) — стоп-лосс в пунктах
- SetProfitTarget(Amount) — тейк-профит в валюте
- SetProfitTarget_pt(Points) — тейк-профит в пунктах
- SetExitOnClose — закрытие позиции в конце сессии
- SetBreakEven(Amount) — перевод в безубыток в валюте
- SetBreakEven_pt(Points) — перевод в безубыток в пунктах

## Безопасные имена

Используй описательные имена для своих переменных, например:
`TrendEMA`, `SignalActive`, `EntryAllowed`, `BarsInTrade`, `DailyHigh_Val`, `SessionOpen_Price`, `VolFilter`
