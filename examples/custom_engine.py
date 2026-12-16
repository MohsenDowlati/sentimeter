import re

from sentimeter import (
    SentimentAnalyzer,
    SentimentEngine,
    SentimentLabel,
    SentimentResult,
)


class KeywordEngine(SentimentEngine):
    POSITIVE_WORDS = {
        "good",
        "great",
        "excellent",
        "amazing",
        "love",
    }

    NEGATIVE_WORDS = {
        "bad",
        "terrible",
        "awful",
        "hate",
        "worst",
    }

    @property
    def name(self) -> str:
        return "keyword"

    def analyze(self, text: str) -> SentimentResult:
        words = re.findall(r"\b\w+\b", text.lower())

        positive_count = sum(word in self.POSITIVE_WORDS for word in words)

        negative_count = sum(word in self.NEGATIVE_WORDS for word in words)

        total = len(words)

        if total == 0:
            return SentimentResult(
                label=SentimentLabel.NEUTRAL,
                positive=0.0,
                negative=0.0,
                neutral=1.0,
                compound=0.0,
                engine=self.name,
            )

        positive = positive_count / total
        negative = negative_count / total

        neutral = (total - positive_count - negative_count) / total

        compound = positive - negative

        if compound > 0:
            label = SentimentLabel.POSITIVE
        elif compound < 0:
            label = SentimentLabel.NEGATIVE
        else:
            label = SentimentLabel.NEUTRAL

        return SentimentResult(
            label=label,
            positive=positive,
            negative=negative,
            neutral=neutral,
            compound=compound,
            engine=self.name,
        )


def main() -> None:
    analyzer = SentimentAnalyzer(engine=KeywordEngine())

    samples = [
        "This product is excellent.",
        "The service was terrible.",
        "The package arrived today.",
    ]

    for text in samples:
        result = analyzer.analyze(text)

        print(f"{result.engine:8} | {result.label:8} | {result.compound:+.4f} | {text}")


if __name__ == "__main__":
    main()
