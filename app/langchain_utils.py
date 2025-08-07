"""
LangChain integration for tariff system: smart analysis & context-aware responses.
"""

import logging
import os
from typing import Dict, List, Optional
import openai
from langchain.chat_models import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.chains import ConversationChain
from langchain.memory import ConversationSummaryBufferMemory

logger = logging.getLogger(__name__)

# Setup OpenAI API key
openai.api_key = os.getenv("OPENAI_API_KEY")

# Initialize Chat LLM
try:
    llm = ChatOpenAI(
        model="gpt-3.5-turbo",
        temperature=0.3,
        openai_api_key=os.getenv("OPENAI_API_KEY")
    )
    logger.info("LLM initialized successfully")
except Exception as e:
    logger.error(f"Failed to init LLM: {e}")
    llm = None


def format_context_for_llm(context):
    """Formats context dict or string for LLM input."""
    if isinstance(context, dict):
        return "\n".join(f"{k}: {v}" for k, v in context.items() if v and v != 'N/A')
    return str(context)


def format_materials_for_analysis(materials):
    """Formats a list of materials or a string for LLM."""
    if isinstance(materials, list):
        parts = []
        for i, mat in enumerate(materials, 1):
            if isinstance(mat, dict):
                info = "\n".join(f"  {k}: {v}" for k, v in mat.items())
                parts.append(f"Material {i}:\n{info}")
            else:
                parts.append(f"Material {i}: {mat}")
        return "\n\n".join(parts)
    return str(materials)


def generate_answer_with_context(query: str, context) -> str:
    """Generate analysis answer based on product context."""
    if not llm or not context:
        return "Unable to generate AI analysis at this time."

    prompt_template = """
You are a tariff and trade expert. Based on the product info below, provide a concise, actionable analysis.

Product Context:
{context}

User Question: {query}

Response should include:
1. Direct answer
2. Tariff implications
3. Practical recommendations
4. Cost optimization opportunities
"""
    prompt = ChatPromptTemplate.from_template(prompt_template)
    try:
        chain = prompt | llm
        response = chain.invoke({
            "context": format_context_for_llm(context),
            "query": query
        })
        return response.content
    except Exception as e:
        logger.error(f"LLM generation error: {e}")
        return "Analysis temporarily unavailable. Please try again."


def summarize_material_options(materials_data) -> str:
    """Analyze and compare material options."""
    if not llm or not materials_data:
        return "Material analysis unavailable."

    prompt_template = """
Analyze these material options for international trade:

Materials Data:
{materials}

Include:
- Cost analysis
- Trade benefits
- Supply chain considerations
- Recommendation with reasons
Format as a clear summary for procurement.
"""
    prompt = ChatPromptTemplate.from_template(prompt_template)
    try:
        chain = prompt | llm
        response = chain.invoke({
            "materials": format_materials_for_analysis(materials_data)
        })
        return response.content
    except Exception as e:
        logger.error(f"Material analysis error: {e}")
        return "Material comparison temporarily unavailable."


def analyze_tariff_impact(product_data: Dict, country_comparisons: Optional[Dict] = None) -> str:
    """Provide tariff impact analysis with strategic recommendations."""
    if not llm:
        return "Advanced tariff analysis unavailable."

    context = [
        f"Product: {product_data.get('Description', 'Unknown')}",
        f"Origin: {product_data.get('Country_of_Origin', 'Unknown')}",
        f"HTS Code: {product_data.get('HTS_Code', 'Unknown')}",
        f"General Duty: {product_data.get('General_Duty_Rate', 'Unknown')}",
        f"FTA Rate: {product_data.get('Special_Duty_Rate', 'Unknown')}"
    ]

    if country_comparisons:
        context.append("Country Alternatives:")
        for country, data in country_comparisons.items():
            context.append(f"- {country}: {data.get('duty_rate', 'N/A')} duty")

    prompt_template = """
As a trade expert, provide a strategic assessment for this import scenario:

{context}

Include:
- Current tariff position
- Optimization opportunities
- Risk factors
- Action plan

Keep it actionable for procurement teams.
"""
    prompt = ChatPromptTemplate.from_template(prompt_template)
    try:
        chain = prompt | llm
        response = chain.invoke({"context": "\n".join(context)})
        return response.content
    except Exception as e:
        logger.error(f"Tariff impact error: {e}")
        return "Advanced tariff analysis temporarily unavailable."


def generate_country_comparison_insights(current_product: Dict, alternatives: List[Dict]) -> str:
    """Provide sourcing strategy insights for country alternatives."""
    if not llm or not alternatives:
        return "Country comparison insights unavailable."

    current_country = current_product.get('Country_of_Origin', 'Current')
    product_name = current_product.get('Description', 'Product')

    alt_summary = [f"- {alt.get('country', 'Unknown')}: {alt.get('advantage', 'Comparison')}" for alt in alternatives[:3]]

    prompt_template = """
Provide sourcing strategy for:

Product: {product}
Current Source: {current_country}

Alternatives:
{alternatives}

Include:
- Strategic advantages
- Risks
- Implementation steps
- Timeline

Keep it concise and action-oriented.
"""
    prompt = ChatPromptTemplate.from_template(prompt_template)
    try:
        chain = prompt | llm
        resp = chain.invoke({
            "product": product_name,
            "current_country": current_country,
            "alternatives": "\n".join(alt_summary)
        })
        return resp.content
    except Exception as e:
        logger.error(f"Country comparison error: {e}")
        return "Strategic insights temporarily unavailable."


def create_conversation_memory() -> Optional[ConversationSummaryBufferMemory]:
    """Create conversation memory to maintain chat context."""
    if not llm:
        return None
    try:
        return ConversationSummaryBufferMemory(
            llm=llm,
            max_token_limit=1000,
            return_messages=True
        )
    except Exception as e:
        logger.error(f"Memory creation error: {e}")
        return None


def generate_smart_search_suggestions(failed_query: str, products: List[str]) -> List[str]:
    """Suggest alternative search terms if no results found."""
    if not llm:
        return ["Try alternative search terms", "Check spelling", "Use broader categories"]

    sample = products[:10] if products else []

    prompt_template = """
A user searched for "{query}" but got no results.

Sample products:
{sample_products}

Suggest 3-5 alternative search terms focused on:
- Similar categories
- Alternative names
- Broader classes
- Common trade terms

List only the suggestions, one per line.
"""
    prompt = ChatPromptTemplate.from_template(prompt_template)
    try:
        chain = prompt | llm
        response = chain.invoke({
            "query": failed_query,
            "sample_products": "\n".join(f"- {p}" for p in sample)
        })
        suggestions = [line.strip() for line in response.content.splitlines() if line.strip()]
        return suggestions[:5]
    except Exception as e:
        logger.error(f"Smart suggestions error: {e}")
        return ["Try more general terms", "Check product categories", "Use HTS codes"]


def enhance_chatbot_response(user_query: str, basic_response: str, context: Optional = None) -> str:
    """Enhance bot response with context-aware LLM improvements."""
    if not llm:
        return basic_response

    ctx_text = f"\nContext: {format_context_for_llm(context)}" if context else ""

    prompt_template = """
Improve this tariff system response:

Original Query: {query}
Basic Response: {response}
{context}

Enhance by:
- Being more helpful and conversational
- Adding trade insights
- Suggesting next steps
- Keeping professional tone

Keep it concise but engaging.
"""
    prompt = ChatPromptTemplate.from_template(prompt_template)
    try:
        chain = prompt | llm
        enhanced = chain.invoke({
            "query": user_query,
            "response": basic_response,
            "context": ctx_text
        })
        return enhanced.content
    except Exception as e:
        logger.error(f"Response enhancement error: {e}")
        return basic_response


def generate_hts_classification_explanation(product_desc: str, hts_code: str) -> str:
    """Explain HTS classification using LLM."""
    if not llm:
        return "HTS classification explanation unavailable."

    prompt_template = """
Explain why HTS code {hts_code} applies to the product "{product}".

Include:
- Classification logic
- HTS code structure
- Trade implications
- Verification tips

Keep it clear for non-experts but accurate.
"""
    prompt = ChatPromptTemplate.from_template(prompt_template)
    try:
        chain = prompt | llm
        response = chain.invoke({"product": product_desc, "hts_code": hts_code})
        return response.content
    except Exception as e:
        logger.error(f"HTS explanation error: {e}")
        return "Classification explanation temporarily unavailable."
