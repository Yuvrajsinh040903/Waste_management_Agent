import os
from dotenv import load_dotenv
from google import genai
from groq_service import call_groq_service


load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", None)
GROQ_API_KEY = os.getenv("GROQ_API_KEY", None)

# client = genai.Client(api_key=GEMINI_API_KEY)

# response = client.models.generate_content(
#     model="gemini-2.5-flash",
#     contents="Explain how AI works in a few words",
# )

# print(response.text)


response = call_groq_service(API_KEY=GROQ_API_KEY)