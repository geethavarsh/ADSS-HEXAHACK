# Implementation and handover

## Design
Inventory every screen, including placeholders, errors, onboarding and accessible labels; extend the supplied initial dictionary. Review translations with fluent speakers. Use icons and text alongside colour; connect alerts to actual events and initialize buzzer only after user interaction.

## Integration procedure
1. Review the existing application and identify the actual integration point.
2. Copy source files into the appropriate application module without overwriting existing work.
3. Run the local tests and connect to the real application.
4. Record actual acceptance evidence and explain the changes to the mentor.

## Verification
Run `node --test tests/*.test.mjs`. Load locales.json in the existing frontend, mark visible labels with data-i18n, and call applyLanguage on selection.

## Limitations
No full application integration or field-device validation has been performed in this package.
