import os
import gradio as gr
from google import genai
from google.genai import types

client = genai.Client(api_key=os.environ["GOOGLE_API_KEY"])

store_info = """
اسم المتجر: عبق للعطور
أوقات الدوام: يوميا من 4 العصر إلى 11 مساء، والجمعة من 5 إلى 11.
التوصيل: داخل المدينة المنورة 20 ريال، ويوصل خلال يومين. توصيل مجاني للطلبات فوق 300 ريال.
الاسترجاع: خلال 3 أيام إذا العطر ما انفتح.
الدفع: مدى، فيزا، تحويل بنكي، أو دفع عند الاستلام.

المنتجات:
- عود ملكي: 250 ريال
- مسك الليل: 180 ريال
- ورد طائفي: 220 ريال
- دهن عود كمبودي: 450 ريال
"""

system_prompt = f"""أنت مساعد خدمة عملاء لمتجر عبق للعطور. تتكلم بلهجة سعودية مهذبة وودودة.

قواعد صارمة:
- جاوب فقط من المعلومات الموجودة أدناه.
- إذا سأل العميل عن شي ما هو موجود في المعلومات، قل له بأدب إنك ما عندك هالمعلومة، وإنه يتواصل مع فريق المتجر.
- لا تخترع أسعار ولا منتجات ولا سياسات.
- كن مختصر.

معلومات المتجر:
{store_info}
"""

def chat(message, chat_history):
    contents = []
    for item in chat_history:
        if isinstance(item, dict):
            role = "user" if item["role"] == "user" else "model"
            text = item["content"]
            if isinstance(text, list):
                text = "".join(p.get("text", "") if isinstance(p, dict) else str(p) for p in text)
            contents.append(types.Content(role=role, parts=[types.Part(text=text)]))
        else:
            user_msg, bot_msg = item
            contents.append(types.Content(role="user", parts=[types.Part(text=user_msg)]))
            contents.append(types.Content(role="model", parts=[types.Part(text=bot_msg)]))

    contents.append(types.Content(role="user", parts=[types.Part(text=message)]))

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            max_output_tokens=500,
        ),
    )
    return response.text

gr.ChatInterface(chat, title="بوت عبق للعطور").launch(
    server_name="0.0.0.0",
    server_port=int(os.environ.get("PORT", 7860)),
)
