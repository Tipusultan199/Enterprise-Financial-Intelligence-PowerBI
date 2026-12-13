# DAX measure catalog

## Gross sales

Performance

```dax
SUM(Financials[Gross])
```

## Discounts

Performance

```dax
SUM(Financials[Discount])
```

## Net sales

Performance

```dax
SUM(Financials[Net])
```

## Cost of goods

Performance

```dax
SUM(Financials[Cost])
```

## Gross profit

Performance

```dax
SUM(Financials[Profit])
```

## Gross margin

Performance

```dax
DIVIDE([Gross profit], [Net sales])
```

## Discount rate

Performance

```dax
DIVIDE([Discounts], [Gross sales])
```

## Loss rows

Performance

```dax
COALESCE(COUNTROWS(FILTER(Financials, Financials[Profit] < 0)), 0)
```

## Loss exposure

Performance

```dax
-SUMX(Financials, MIN(0, Financials[Profit]))
```

## Selected cap

Enterprise pricing

```dax
SELECTEDVALUE(Policy[Cap], 0.04)
```

## Enterprise profit

Enterprise pricing

```dax
CALCULATE([Gross profit], KEEPFILTERS(Customers[Segment] = "Enterprise"))
```

## Discount savings

Enterprise pricing

```dax
VAR CeilingRate = [Selected cap] RETURN CALCULATE(SUMX(Financials, MAX(0, Financials[Discount] - Financials[Gross] * CeilingRate)), KEEPFILTERS(Customers[Segment] = "Enterprise"))
```

## Scenario profit

Enterprise pricing

```dax
[Enterprise profit] + [Discount savings]
```

## Affected rows

Enterprise pricing

```dax
VAR CeilingRate = [Selected cap] RETURN COALESCE(COUNTROWS(FILTER(Financials, RELATED(Customers[Segment]) = "Enterprise" && Financials[Discount] > Financials[Gross] * CeilingRate)), 0)
```

## Gross 2013

Matched months

```dax
CALCULATE([Gross sales], FILTER(ALL('Period'), 'Period'[Month] >= "2013-09" && 'Period'[Month] <= "2013-12"))
```

## Discount 2013

Matched months

```dax
CALCULATE([Discounts], FILTER(ALL('Period'), 'Period'[Month] >= "2013-09" && 'Period'[Month] <= "2013-12"))
```

## Cost 2013

Matched months

```dax
CALCULATE([Cost of goods], FILTER(ALL('Period'), 'Period'[Month] >= "2013-09" && 'Period'[Month] <= "2013-12"))
```

## Sales 2013

Matched months

```dax
CALCULATE([Net sales], FILTER(ALL('Period'), 'Period'[Month] >= "2013-09" && 'Period'[Month] <= "2013-12"))
```

## Profit 2013

Matched months

```dax
CALCULATE([Gross profit], FILTER(ALL('Period'), 'Period'[Month] >= "2013-09" && 'Period'[Month] <= "2013-12"))
```

## Gross 2014

Matched months

```dax
CALCULATE([Gross sales], FILTER(ALL('Period'), 'Period'[Month] >= "2014-09" && 'Period'[Month] <= "2014-12"))
```

## Discount 2014

Matched months

```dax
CALCULATE([Discounts], FILTER(ALL('Period'), 'Period'[Month] >= "2014-09" && 'Period'[Month] <= "2014-12"))
```

## Cost 2014

Matched months

```dax
CALCULATE([Cost of goods], FILTER(ALL('Period'), 'Period'[Month] >= "2014-09" && 'Period'[Month] <= "2014-12"))
```

## Sales 2014

Matched months

```dax
CALCULATE([Net sales], FILTER(ALL('Period'), 'Period'[Month] >= "2014-09" && 'Period'[Month] <= "2014-12"))
```

## Profit 2014

Matched months

```dax
CALCULATE([Gross profit], FILTER(ALL('Period'), 'Period'[Month] >= "2014-09" && 'Period'[Month] <= "2014-12"))
```

## Sales growth

Matched months

```dax
DIVIDE([Sales 2014] - [Sales 2013], [Sales 2013])
```

## Profit change

Matched months

```dax
[Profit 2014] - [Profit 2013]
```

## Profit growth

Matched months

```dax
DIVIDE([Profit change], [Profit 2013])
```

## Gross effect

Matched months

```dax
[Gross 2014] - [Gross 2013]
```

## Discount effect

Matched months

```dax
[Discount 2013] - [Discount 2014]
```

## Cost effect

Matched months

```dax
[Cost 2013] - [Cost 2014]
```

## Bridge residual

Matched months

```dax
[Profit change] - [Gross effect] - [Discount effect] - [Cost effect]
```

## Margin delta bp

Matched months

```dax
IF([Sales 2013] > 0 && [Sales 2014] > 0, 10000 * (DIVIDE([Profit 2014], [Sales 2014]) - DIVIDE([Profit 2013], [Sales 2013])))
```

## Market rank

Risk

```dax
IF(ISINSCOPE(Markets[Country]), RANKX(ALLSELECTED(Markets[Country]), [Loss exposure], , DESC, DENSE))
```

## Exposure share

Risk

```dax
DIVIDE([Loss exposure], CALCULATE([Loss exposure], ALLSELECTED(Markets[Country])))
```

## Source rows

Risk

```dax
COUNTROWS(Financials)
```

## Loss rate

Risk

```dax
DIVIDE([Loss rows], [Source rows])
```

## Selected attrition

Enterprise pricing

```dax
SELECTEDVALUE(Demand[Attrition], 0.02)
```

## Repriced sales

Enterprise pricing

```dax
VAR RateLimit = [Selected cap] RETURN CALCULATE(SUMX(Financials, IF(Financials[Discount] > Financials[Gross] * RateLimit, Financials[Gross] * (1 - RateLimit), 0)), KEEPFILTERS(Customers[Segment] = "Enterprise"))
```

## Revenue at risk

Enterprise pricing

```dax
[Repriced sales] * [Selected attrition]
```

## Stressed profit

Enterprise pricing

```dax
[Scenario profit] - [Revenue at risk]
```

## Net improvement

Enterprise pricing

```dax
[Stressed profit] - [Enterprise profit]
```

## Break-even attrition

Enterprise pricing

```dax
IF([Scenario profit] >= 0, DIVIDE([Scenario profit], [Repriced sales]))
```
