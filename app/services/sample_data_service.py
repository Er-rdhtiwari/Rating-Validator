import pandas as pd

from app.config import Settings, get_settings


HLD_CONTENT = """# HLD - Rating Validator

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
"""


LLD_CONTENT = """# LLD - Voice SMS Data Rating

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
"""


RATING_RULES_CONTENT = """# Rating Rules

## Voice UK India Tariff
Voice call from UK to India costs 0.50 GBP per minute without bundle. Calls are
charged in 60-second increments. VOICE100 bundle gives first 100 minutes free.
After VOICE100 exhaustion, standard charge applies.

## SMS Japan China Tariff
SMS from Japan to China costs 0.20 GBP per SMS without bundle. SMS50 bundle
gives first 50 SMS free. After SMS50 exhaustion, standard SMS charge applies.

## Data Zone 2 Tariff
Zone 2 data costs 2.00 GBP per GB without bundle. DATA1GB bundle gives first
1 GB free. After bundle exhaustion, out-of-bundle charge applies.

## Zones
Zone 1 includes UK, India, Germany, France. Zone 2 includes Japan, China,
Singapore.

## Edge Rules
Negative and edge scenarios must include inactive bundle, expired bundle,
unsupported country pair, missing balance, bundle exhaustion, out-of-bundle
usage, and rounding rule validation.
"""


MOCK_RESULTS = [
    ("TC_001", 0.50, 0.50),
    ("TC_002", 1.00, 1.00),
    ("TC_003", 0.00, 0.00),
    ("TC_004", 1.00, 1.50),
    ("TC_005", 0.50, 0.50),
    ("TC_006", 0.50, 0.50),
    ("TC_007", 0.00, 0.00),
    ("TC_008", 0.20, 0.20),
    ("TC_009", 0.00, 0.00),
    ("TC_010", 1.00, 1.00),
    ("TC_011", 0.40, 0.40),
    ("TC_012", 0.20, 0.20),
    ("TC_013", 2.00, 2.00),
    ("TC_014", 0.00, 0.00),
    ("TC_015", 1.00, 1.00),
    ("TC_016", 2.00, 0.00),
    ("TC_017", 0.00, 0.00),
    ("TC_018", 0.00, 0.00),
]


def create_sample_data(settings: Settings | None = None) -> dict[str, list[str]]:
    settings = settings or get_settings()
    settings.sample_docs_dir.mkdir(parents=True, exist_ok=True)
    settings.input_dir.mkdir(parents=True, exist_ok=True)
    settings.output_dir.mkdir(parents=True, exist_ok=True)

    docs = {
        "hld_rating_validator.md": HLD_CONTENT,
        "lld_voice_sms_data_rating.md": LLD_CONTENT,
        "rating_rules.md": RATING_RULES_CONTENT,
    }
    created_docs: list[str] = []
    for filename, content in docs.items():
        path = settings.sample_docs_dir / filename
        path.write_text(content, encoding="utf-8")
        created_docs.append(str(path))

    results_path = settings.input_dir / "mock_execution_results.csv"
    df = pd.DataFrame(
        MOCK_RESULTS,
        columns=["test_case_id", "expected_charge", "actual_charge"],
    )
    df["currency"] = "GBP"
    df.to_csv(results_path, index=False)

    return {"documents": created_docs, "inputs": [str(results_path)]}
