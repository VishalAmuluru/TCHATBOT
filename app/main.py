# app/main.py
import logging
from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
import os
import openai

load_dotenv()

from app.data_utils import load_trade_data, search_products_by_keywords, find_similar_products
from app.tariff_calculation import calculate_total_landed_cost
from app.whatif_simulation import analyze_country_tariff_differences
from app.material_optimization import analyze_material_alternatives


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ConversationTurn(BaseModel):
    role: str
    content: str


class ProductSearchRequest(BaseModel):
    question: str
    history: List[ConversationTurn] = []


class FeatureAnalysisRequest(BaseModel):
    feature: str
    context: Dict
    history: List[ConversationTurn] = []
    extra: Optional[Dict] = None


class ChatBotRequest(BaseModel):
    feature_context: str
    chat_history: List[ConversationTurn] = []


app = FastAPI(
    title="International Trade Assistant API",
    description="API for HTS code lookup, tariff analysis, and chatbot",
    version="2.1.0",
)


def create_product_info_table(product):
    return (
        f"| Trade Info       | Details                      |\n"
        f"|------------------|------------------------------|\n"
        f"| **HTS Classification** | `{product.get('HTS_Code', 'N/A')}`        |\n"
        f"| **Description**        | {product.get('Description', 'Unknown')} |\n"
        f"| **General Duty Rate**  | {product.get('General_Duty_Rate', 'N/A')}|\n"
        f"| **Special/FTA Rate**   | {product.get('Special_Duty_Rate', 'N/A')}|\n"
        f"| **Country of Origin**  | {product.get('Country_of_Origin', 'Unknown')}|\n"
    )


def generate_feature_menu():
    return (
        "### Next Steps:\n\n"
        "**Available Analysis:**\n"
        "1. Tariff Impact Calculation\n"
        "2. International Tariff Simulation\n"
        "3. Material Optimization\n"
        "4. Custom Report Download\n\n"
        "Select a feature or describe what analysis you need."
    )


def report_placeholder(product):
    name = product.get('Description', 'Selected Product')
    return (
        f"##  Comprehensive Trade Report for {name}\n\n"
        "Report generation coming soon, including tariff analysis, trends, cost optimization, and compliance.\n"
        "Meanwhile, use available analysis features or contact our specialists."
    )


@app.post("/chat")
async def product_search(req: ProductSearchRequest):
    try:
        data = load_trade_data()
        if data.empty:
            logger.error("Trade data unavailable")
            raise HTTPException(status_code=503, detail="Trade data temporarily unavailable")

        query = req.question.strip()
        logger.info(f"Search query: '{query}'")

        keywords = search_products_by_keywords(data, query)
        if not keywords.empty:
            product = keywords.iloc[0].to_dict()
            table = create_product_info_table(product)
            response = f"**Product Information:**\n{table}\n{generate_feature_menu()}"
            return {"response": response, "result": product}

        logger.info("No keyword match, attempting semantic search")
        similar, score = find_similar_products(data, query)
        if similar is not None and score > 0.45:
            product = similar.to_dict()
            table = create_product_info_table(product)
            response = (
                f"🔍 No exact match found. Closest product (confidence: {score:.2f}):\n"
                f"{table}\n{generate_feature_menu()}"
            )
            return {"response": response, "result": product}

        logger.info("No matches found")
        return {
            "response": (
                " No matching products or HTS codes found. Please try:\n"
                "• More specific product names (e.g., 'steel pipes')\n"
                "• HTS code numbers (e.g., '1006.30')\n"
                "• Broader categories (electronics, textiles)\n"
                "Try different search terms."
            ),
            "result": None,
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Search error: {e}")
        raise HTTPException(status_code=500, detail="Search service temporarily unavailable")

#anlayslis feautre endpoint 
@app.post("/feature")
async def feature_analysis(req: FeatureAnalysisRequest):
    feature = req.feature
    context = req.context
    extra = req.extra or {}

    if not context:
        return {
            "response": (
                " Please search for a product before using analysis features.\n"
                "Search by HTS code or product name, then select an analysis."
            )
        }

    logger.info(f"Feature requested: '{feature}'")

    try:
        if feature == "Tariff Impact Calculation":
            qty = extra.get("quantity", 1)
            result = calculate_total_landed_cost(context, qty)
        elif feature == "International Tariff Simulation":
            country = extra.get("country")
            data = load_trade_data()
            result = analyze_country_tariff_differences(data, context, country)
        elif feature == "Material Optimization":
            result = analyze_material_alternatives(context)
        elif feature == "Custom Report Download":
            result = report_placeholder(context)
        else:
            return {
                "response": (
                    f" Feature not recognized: '{feature}'.\n"
                    "Available: Tariff Impact Calculation, International Tariff Simulation, "
                    "Material Optimization, Custom Report Download"
                )
            }
        return {"response": result}
    except Exception as e:
        logger.error(f"Feature analysis error: {e}")
        return {
            "response": (
                " Analysis temporarily unavailable due to technical issues. "
                "Please try again later or contact support."
            )
        }

# Chatbot Interaction Endpoint
@app.post("/chatbot")
async def chatbot_endpoint(req: ChatBotRequest):
    try:
        api_key = os.getenv("OPENAI_API_KEY", "")
        if not api_key:
            logger.error("Missing OpenAI API key")
            return {"response": "Bot error: Missing OpenAI API key."}

        client = openai.OpenAI(api_key=api_key)

        messages = [{"role": "system", "content": f"You are a knowledgeable trade chatbot. Context:\n{req.feature_context}"}]

        for turn in req.chat_history:
            role = "assistant" if turn.role.lower() == "bot" else "user"
            messages.append({"role": role, "content": turn.content})

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            max_tokens=600,
            temperature=0.25,
        )

        return {"response": response.choices[0].message.content.strip()}
    except Exception as e:
        logger.error(f"Chatbot error: {e}")
        return {"response": f"Bot error: {e}"}


if __name__ == "__main__":
    import uvicorn

    logger.info("Starting Tariff Management API server")
    uvicorn.run(app, host="0.0.0.0", port=8000)
