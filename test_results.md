# Test Results

Model: openai/gpt-oss-20b (via Groq). APIs: Open-Meteo (weather) and ExchangeRate-API (currency).

## 1. Weather question
**Question:** What's the weather in Kano?
**Tool used:** weather_tool (city: Kano)
**Response:**
Weather in Kano (Nigeria)
- Temperature: 20.7 °C
- Wind speed: 11.3 km/h

## 2. Currency question
**Question:** How much is 100 USD in Naira?
**Tool used:** currency_tool (from USD, to NGN, amount 100)
**Response:** 100.0 USD = 136,670.14 NGN (1 USD = 1,366.70 NGN; rates last updated Wed, 02 Dec 2026 00:02:32 +0000)

**Bug found and fixed:** on the first two runs the tool returned the correct data, but the model wrote the rate as 1 USD = 13.667 NGN (decimal point in the wrong place), even though the converted total was right. A stricter system prompt did not fix it. The fix was to have the tool return a preformatted `summary` sentence that the model repeats word for word.

## 3. Invalid location
**Question:** What's the weather in Xyzqwerty?
**Tool used:** weather_tool (city: Xyzqwerty)
**Response:** The assistant said it couldn't find a city called "Xyzqwerty", asked the user to double-check the spelling or try a different city name, and offered to look up the weather again.

## 4. Invalid currency
**Question:** Convert 50 ZZZ to NGN
**Tool used:** currency_tool (from ZZZ, to NGN, amount 50)
**Response:** The assistant said "ZZZ" isn't a recognized currency code, so it couldn't convert, and asked the user to check the currency and give a valid 3-letter code such as USD, EUR or GBP.

## 5. Comparison question (two tool calls)
**Question:** Is it warmer in Lagos or London right now?
**Tools used:** weather_tool (Lagos), then weather_tool (London)
**Response:** Lagos is warmer right now. Lagos: 28.4 °C, London: 13.2 °C, so Lagos is about 15 °C warmer.

## Extra: off-topic question
**Question:** Who won the football match yesterday?
**Tools used:** none
**Response:** The assistant said it can only help with real-time weather or currency conversions, and invited a question on either.

## Error handling evidence
- AI service unreachable (Wi-Fi off): the assistant replied "Sorry, the AI service had a problem. Please try again." (debug line: APIConnectionError)
- Weather API unreachable (simulated with an invalid address): {'error': 'The weather service is unavailable right now.'}
- Weather API timeout (simulated with a 0.001 s limit): {'error': 'The weather service took too long to respond.'}
- Invalid city and invalid currency: handled by the tools and explained kindly by the assistant (tests 3 and 4).