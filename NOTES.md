# Notes: API Limitations and Risks

## APIs used
- **Open-Meteo** (weather): a geocoding call turns a city name into coordinates, then a forecast call returns current temperature and wind speed. No API key needed.
- **ExchangeRate-API open endpoint** (currency): returns the latest rates for a base currency. No API key needed.

## Limitations I found
- **Weather location is approximate.** The forecast API snaps the requested coordinates to a nearby grid point (I asked for 12.00012, 8.51672 and got 11.98594, 8.48294), so the result is for the general area, not the exact spot.
- **Ambiguous city names.** The geocoder returns only the top match, so a name shared by several places could return the wrong one.
- **Exchange rates are not live.** The currency API updates about once a day, so rates can be up to 24 hours old. They are not suitable for trading or payments.
- **Different failure formats.** A bad city returns a response with no `results` field and no error message. A bad currency returns `"result": "error"`. Each needed its own check in the code.
- **Free services have no guarantees.** Both APIs can rate-limit, change, or go offline. The code uses a 10-second timeout and returns a friendly error message instead of crashing.

## Risks of using an LLM on top of the APIs
- **The model can misreport correct data.** On two test runs the tool returned the right rate (1 USD = 1,366.70 NGN) but the model wrote 13.667. A stricter system prompt did not fix this. The fix was to have the tool return a preformatted `summary` sentence that the model repeats word for word.
- **The AI service itself can fail.** Provider models get renamed or retired (my first model name stopped working with a "not found" error). The assistant catches AI-service errors and shows a polite message.
- **API keys.** The Groq key lives only in `.env`, which `.gitignore` blocks. `.env.example` contains only a placeholder. Keys that were exposed during development were deleted and replaced.

## Error handling summary
- Invalid city: friendly message asking the user to check the spelling.
- Invalid currency code: friendly message asking for a valid 3-letter code.
- API unreachable: the tool returns "The weather service is unavailable right now." (tested by pointing the call at an invalid address).
- Timeout: the tool returns "The weather service took too long to respond." (tested with a 0.001 s limit).
- AI service unreachable (Wi-Fi off): the assistant shows "Sorry, the AI service had a problem. Please try again."
- Off-topic questions: the assistant says it can only help with weather and currency.