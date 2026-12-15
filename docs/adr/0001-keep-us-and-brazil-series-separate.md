# 0001. Keep the US FAF series and each Brazilian source as separate series

Status: accepted

## Context
FAF5 is a modeled US estimate with future scenario years. ANTT railway data are declared
administrative movements; ANAC, ANP and ANTAQ each count a different population (airport stages,
gas transfer points, port handling) in different units. The same physical cargo can appear in
more than one Brazilian source.

## Decision
Each source keeps its own tables, units and documentation. Nothing concatenates FAF with a
Brazilian series, and no page sums Brazilian sources into a national modal share.

## Consequences
Charts cannot show one "total freight" number. In exchange, every figure keeps the meaning its
source gives it, and FAF scenario years are never presented as observations.
