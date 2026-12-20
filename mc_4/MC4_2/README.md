# MC4 – Multilingual interface and alerts

Member 2: GANESH A

## Objective
Contribute to R5.1, R5.2 of ADSS Phase-2 while preserving previous MC work.

## Implementation
Inventory every screen, including placeholders, errors, onboarding and accessible labels; extend the supplied initial dictionary. Review translations with fluent speakers. Use icons and text alongside colour; connect alerts to actual events and initialize buzzer only after user interaction.

## Run and test
Run `node --test tests/*.test.mjs`. Load locales.json in the existing frontend, mark visible labels with data-i18n, and call applyLanguage on selection.

## Status
Starter implementation and local unit-test sources supplied. Integration and acceptance evidence remain pending.

## Suggested commit
`MC4 - Multilingual interface and alerts`
