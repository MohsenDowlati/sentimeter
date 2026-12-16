import json

from sentimeter import SentimentAnalyzer


def main() -> None:
    analyzer = SentimentAnalyzer()

    samples = [
        "I absolutely love this product!",
        "This is the worst service ever.",
        "The package arrived today.",
        "@mohsen This is AMAZING!!! 😍",
        "I do not like this product.",
    ]

    for text in samples:
        result = analyzer.analyze(text)

        print("=" * 60)
        print(f"Text:     {text}")
        print(f"Label:    {result.label}")
        print(f"Compound: {result.compound:+.4f}")
        print(f"Positive: {result.positive:.3f}")
        print(f"Negative: {result.negative:.3f}")
        print(f"Neutral:  {result.neutral:.3f}")
        print(f"Engine:   {result.engine}")

    result = analyzer.analyze("Sentimeter is great!")

    print("\nJSON serialization:")

    print(
        json.dumps(
            result.to_dict(),
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
