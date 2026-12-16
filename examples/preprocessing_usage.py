from sentimeter import (
    PreprocessingConfig,
    TextPreprocessor,
)


def main() -> None:
    preprocessor = TextPreprocessor()

    samples = [
        "@mohsen I REALLY love this!!! 😍",
        "Terrible service https://example.com",
        "#Amazing product &amp; great quality",
        "<p>I don't like this at all.</p>",
        "  This   product\nis excellent!  ",
    ]

    print("Default preprocessing")
    print("-" * 50)

    for sample in samples:
        cleaned = preprocessor.preprocess(sample)

        print(f"Original: {sample!r}")
        print(f"Cleaned:  {cleaned!r}")
        print()

    custom_config = PreprocessingConfig(
        remove_urls=False,
        remove_mentions=False,
    )

    custom_preprocessor = TextPreprocessor(custom_config)

    text = "@mohsen_dowlati Great product! https://github.com/MohsenDowlati/sentimeter"

    print("Custom preprocessing")
    print("-" * 50)
    print(f"Original: {text}")
    print(f"Cleaned:  {custom_preprocessor.preprocess(text)}")


if __name__ == "__main__":
    main()
