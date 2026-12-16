from collections import Counter

from sentimeter import SentimentAnalyzer


def main() -> None:

    analyzer = SentimentAnalyzer()

    posts = [
        "Excellent product!",
        "I hate the customer service.",
        "The store opens at nine.",
        "Absolutely amazing experience!",
        "This was a terrible purchase.",
        "The package arrived today.",
        "I really love this!",
        "Awful quality.",
    ]

    results = analyzer.analyze_batch(posts)

    print("Batch analysis")
    print("-" * 60)

    for post, result in zip(
        posts,
        results,
        strict=True,
    ):
        print(f"{result.label.value.upper():8} {result.compound:+.4f} | {post}")

    counts = Counter(result.label.value for result in results)

    print("\nSummary")
    print("-" * 60)
    print(f"Total posts: {len(results)}")

    for label in ("positive", "negative", "neutral"):
        count = counts[label]
        percentage = count / len(results) * 100

        print(f"{label.capitalize():8}: {count} ({percentage:.1f}%)")

    print("\nLazy processing")
    print("-" * 60)

    for result in analyzer.iter_analyze(posts):
        print(f"{result.label}: {result.compound:+.4f}")


if __name__ == "__main__":
    main()
