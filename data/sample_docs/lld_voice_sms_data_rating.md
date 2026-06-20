# LLD - Voice SMS Data Rating

## Voice Processing
The rating component reads source country, destination country, duration,
bundle name, bundle status, balance status, and account status. UK to India
voice calls are supported. Unsupported country pairs must be rejected and marked
for human review if no explicit tariff exists.

## Voice Bundle Handling
VOICE100 bundle gives the first 100 minutes free when the bundle is active and
not expired. After VOICE100 exhaustion, standard charge applies. Inactive bundle
and expired bundle must not give a free allowance.

## SMS Processing
The rating component supports SMS from Japan to China. SMS50 bundle gives first
50 SMS free when active. After SMS50 exhaustion, the standard SMS charge of
0.20 GBP per SMS applies.

## Data Processing
DATA1GB bundle gives the first 1 GB free for Zone 2 data when active. After the
bundle is exhausted, out-of-bundle data charge applies. Inactive or expired
DATA1GB must be ignored for charging.

## Negative Handling
Transactions with missing balance must be rejected before charging. Unsupported
country pair and unsupported zone test cases require human review.
