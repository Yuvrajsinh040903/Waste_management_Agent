from groq import Groq


def call_groq_service(API_KEY):
    client = Groq(api_key=API_KEY)
    completion = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
        {
            "role": "user",
            "content": "How to become a pilot?"
        }
        ],
        temperature=1,
        max_completion_tokens=8192,
        top_p=1,
        reasoning_effort="medium",
        stream=False,
        stop=None
    )

    print(completion.choices[0].message.content)
    return completion
    # for chunk in completion:
    #     print(chunk.choices[0].delta.content or "", end="")
