# HLD - Rating Validator

## Business Objective
The rating validator supports telecom QA validation for voice, SMS, and data
charging. The system must derive test scenarios from requirement documents,
prepare STP cases, create mock RTE execution scripts, and compare expected
charges against execution results.

## Voice Rating Scope
Voice call rating covers calls from UK to India. A voice call from UK to India
costs 0.50 GBP per minute without bundle. Calls are charged in 60-second
increments, so 61 seconds is billed as 2 minutes.

## SMS Rating Scope
SMS rating covers messages from Japan to China. SMS from Japan to China costs
0.20 GBP per SMS without bundle.

## Data Rating Scope
Zone 2 data usage costs 2.00 GBP per GB without bundle. Zone 2 includes Japan,
China, and Singapore.

## Exit Criteria
The test exit report must include passed and failed counts, failure categories,
likely root cause, human review items, and an exit decision.
