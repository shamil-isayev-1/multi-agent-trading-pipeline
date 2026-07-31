# Каталог фильтров для стратегий

Фильтры — дополнительные условия входа. Каждый фильтр имеет параметр `Y` (период), который задаётся через `Inputs`.

---

## Фильтр 1 — Скользящее среднее (MA Filter)

Лонги — только когда `Close > Average(Close, Y)`.
Шорты — только когда `Close < Average(Close, Y)`.

```
Inputs: FilterMA_Period(50);
Variables: FilterMA(0);

FilterMA = Average(Close, FilterMA_Period);

// Условие для лонга:
Close > FilterMA

// Условие для шорта:
Close < FilterMA
```

---

## Фильтр 2 — Моментум (Momentum Filter)

Лонги — только когда `Close > Close[Y]` (цена выше, чем Y баров назад).
Шорты — только когда `Close < Close[Y]`.

```
Inputs: MomPeriod(20);

// Условие для лонга:
Close > Close[MomPeriod]

// Условие для шорта:
Close < Close[MomPeriod]
```

---

## Фильтр 3 — Максимум или минимум первым (High/Low Order Filter)

За последние Y баров определяем, что было позже — максимальный максимум или минимальный минимум.
Если максимум позже минимума — только лонги. Если минимум позже максимума — только шорты.

```
Inputs: HLOrder_Period(20);
Variables: HH_Bar(0), LL_Bar(0);

HH_Bar = HighestBar(High, HLOrder_Period);
LL_Bar = LowestBar(Low, HLOrder_Period);

// HH_Bar / LL_Bar возвращают количество баров назад от текущего.
// Меньшее значение = более недавнее событие.

// Условие для лонга (максимум был позже минимума):
HH_Bar < LL_Bar

// Условие для шорта (минимум был позже максимума):
LL_Bar < HH_Bar
```

---

## Фильтр 4 — ADX (Trend Strength Filter)

Торгуем только когда `ADX(Y) > 15` (есть тренд). При ADX <= 15 — вне рынка.

```
Inputs: ADX_Period(14);
Variables: CurADX(0);

CurADX = ADX(ADX_Period);

// ВАЖНО: ADX — рекурсивная функция, вычислять безусловно, вне if.

// Условие для входа (и лонг, и шорт):
CurADX > 15
```

---

## Фильтр 5 — Двойной моментум (Dual Momentum Filter)

Лонги — только когда цена выше цены Y баров назад И выше цены Y/2 баров назад.
Шорты — наоборот. При противоречивых сигналах краткосрочного и долгосрочного моментума — вне рынка.

```
Inputs: DualMom_Period(20);
Variables: HalfPeriod(0);

HalfPeriod = IntPortion(DualMom_Period / 2);

// Условие для лонга (оба моментума вверх):
Close > Close[DualMom_Period] and Close > Close[HalfPeriod]

// Условие для шорта (оба моментума вниз):
Close < Close[DualMom_Period] and Close < Close[HalfPeriod]

// Если один вверх, другой вниз — сигнал противоречивый, не торгуем
```

---

## Фильтр 6 — Моментум + ADX (Momentum + Trend Filter)

Лонги — только когда `Close > Close[Y]` И `ADX(Y) > 15`.
Шорты — только когда `Close < Close[Y]` И `ADX(Y) > 15`.

```
Inputs: MomADX_Period(14);
Variables: CurADX(0);

CurADX = ADX(MomADX_Period);

// ВАЖНО: ADX — рекурсивная функция, вычислять безусловно, вне if.

// Условие для лонга:
Close > Close[MomADX_Period] and CurADX > 15

// Условие для шорта:
Close < Close[MomADX_Period] and CurADX > 15
```

---

## Фильтр 7 — Высокая волатильность + низкий объём (High ATR + Low Volume)

ATR выше своего среднего И объём ниже своего среднего.
Ситуация: рынок двигается на низком объёме — потенциальный импульс.

```
Inputs: ATRVol_Period(14);
Variables: CurATR(0), AvgATR(0), AvgVol(0);

CurATR = AvgTrueRange(ATRVol_Period);
AvgATR = Average(TrueRange, ATRVol_Period * 2);
AvgVol = Average(Volume, ATRVol_Period);

// Условие для входа:
CurATR > AvgATR and Volume < AvgVol
```

---

## Фильтр 8 — Низкая волатильность + высокий объём (Low ATR + High Volume)

ATR ниже своего среднего И объём выше своего среднего.
Ситуация: рынок сжимается при высоком объёме — потенциальный breakout.

```
Inputs: ATRVol_Period(14);
Variables: CurATR(0), AvgATR(0), AvgVol(0);

CurATR = AvgTrueRange(ATRVol_Period);
AvgATR = Average(TrueRange, ATRVol_Period * 2);
AvgVol = Average(Volume, ATRVol_Period);

// Условие для входа:
CurATR < AvgATR and Volume > AvgVol
```

---

## Использование в стратегиях

Фильтры добавляются как дополнительные условия к блоку входа. Пример с фильтром 1 (MA):

```
Inputs: FilterMA_Period(50), sl(2000), mult(3);
Variables: FilterMA(0), TradeToday(false);

if Date <> Date[1] then
    TradeToday = false;

FilterMA = Average(Close, FilterMA_Period);

if [основное условие входа] and Close > FilterMA
   and not TradeToday and Time >= 830 and Time <= 1430 then begin
    Buy("EN_L") 1 contracts next bar at market;
    TradeToday = true;
end;
```

Фильтры можно комбинировать — просто добавлять условия через `and`.
