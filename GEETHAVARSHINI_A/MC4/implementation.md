# Implementation and handover

## Design
Test each language at 360 px, verify document scrollWidth <= innerWidth, keyboard navigation, focus, contrast and Lighthouse accessibility. Implement replay button and localized step descriptions. CSS alone cannot certify the existing application.

## Integration procedure
1. Review the existing application and identify the actual integration point.
2. Copy source files into the appropriate application module without overwriting existing work.
3. Run the local tests and connect to the real application.
4. Record actual acceptance evidence and explain the changes to the mentor.

## Verification
Run `node --test tests/*.test.mjs`. Add viewport meta tag and responsive.css to actual screens; bind onboarding render callback to translated, accessible UI.

## Limitations
No full application integration or field-device validation has been performed in this package.
