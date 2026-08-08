from graph.workflow import graph


def main():

    result = graph.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "Explain what an LLM gateway "
                        "does in simple terms."
                    ),
                }
            ]
        }
    )

    for message in result["messages"]:

        print(
            "\nAssistant:"
        )

        print(
            message.content
        )


if __name__ == "__main__":
    main()