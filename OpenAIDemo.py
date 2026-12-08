from groq import Groq
import os
from dotenv import load_dotenv


load_dotenv()

api_key = os.getenv('GROQ_API_KEY')

def groq_client ():
     client = Groq(api_key=api_key) 
     return client


def call_openai():
     client = groq_client()
     response = client.chat.completions.create(
          model='openai/gpt-oss-120b',
          messages=[
               {
                    'role':'user',
                    'content':"What is Apple's stock ticker and current price ?"
               }
          ],
          tools=[
               
          ]
     )

     print(response.choices[0].message.content)

call_openai()     