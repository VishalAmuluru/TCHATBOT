# app/material_optimization.py
"""
Material optimization using a dataset-first approach and a robust external analysis fallback.
This version presents all data来源 anonymously to the end-user.
"""

import os
import re
import logging
import pandas as pd
from openai import OpenAI, AuthenticationError, APIConnectionError

logger = logging.getLogger(__name__)

# v1.x+: The client must be instantiated. It uses the OPENAI_API_KEY environment variable.
client = OpenAI()

# --- Main Public Function ---

def analyze_material_alternatives(product_record):
    """
    Main analysis function: checks the dataset first, then uses the fallback for missing data.
    """
    try:
        current_material = product_record.get('Product_Material', 'Unknown')
        suggested_alternative = product_record.get('Alternative_Material')

        if suggested_alternative and suggested_alternative.strip() not in ['N/A', '', None]:
            return create_material_analysis(product_record, current_material, suggested_alternative)
        else:
            return create_research_guidance(product_record, current_material)
            
    except Exception as e:
        logger.error(f"Top-level material analysis error: {e}")
        return create_error_response(product_record)

# --- Data Retrieval Logic (Dataset -> Fallback) ---

def get_material_data(alternative_material, product_info):
    """
    Searches the dataset first. If not found, uses external analysis.
    """
    try:
        from app.data_utils import load_trade_data
        
        df = load_trade_data()
        if not df.empty:
            dataset_result = search_dataset_for_material(df, alternative_material)
            if dataset_result['found']:
                return dataset_result
        
        return get_external_analysis(alternative_material, product_info)
        
    except Exception as e:
        logger.error(f"Material data lookup error: {e}")
        return get_external_analysis(alternative_material, product_info)

# --- Dataset-Specific Functions ---

def search_dataset_for_material(df, material_name):
    """Searches your CSV for actual material data."""
    try:
        material_matches = df[df['Product_Material'].str.contains(material_name, case=False, na=False)]
        
        if not material_matches.empty:
            return {
                'found': True, 'duty_rate': calculate_average_duty(material_matches),
                'fta_programs': get_fta_programs(material_matches), 'supply_regions': get_common_origins(material_matches),
                'cost_estimate': get_cost_range(material_matches), 'data_points': len(material_matches), 'source': 'Internal Dataset'
            }
        return {'found': False}
    except Exception as e:
        logger.error(f"Dataset search error: {e}")
        return {'found': False}

def calculate_average_duty(products_df):
    try:
        rates = products_df['General_Duty_Rate'].str.extract(r'(\d+\.?\d*)', expand=False).astype(float).dropna()
        return f"{rates.mean():.1f}%" if not rates.empty else "Not specified"
    except Exception: return "Analysis required"

def get_common_origins(products_df):
    try:
        origins = products_df['Country_of_Origin'].value_counts().head(3)
        return ", ".join(origins.index) if not origins.empty else "Multiple regions"
    except Exception: return "Multiple regions"

def get_fta_programs(products_df):
    try:
        programs = products_df['FTA_Program'].dropna().unique()
        valid_programs = [p for p in programs if str(p).lower() not in ['none', '', 'n/a']]
        return ", ".join(valid_programs[:3]) if valid_programs else "Standard rates apply"
    except Exception: return "Varies by origin"

def get_cost_range(products_df):
    try:
        costs = products_df['Estimated_Landed_Cost'].astype(float).dropna()
        if len(costs) >= 2: return f"${costs.min():.0f} - ${costs.max():.0f}"
        elif not costs.empty: return f"~${costs.iloc[0]:.0f}"
        return "Quote needed"
    except Exception: return "Variable"

# --- External Analysis Fallback Functions ---

def get_external_analysis(alternative_material, product_info):
    """
    Uses an external service for analysis when dataset information is missing.
    All user-facing text is generic and does not mention the source.
    """
    try:
        prompt = f"""
        Analyze trade implications of substituting '{product_info.get('Product_Material', 'the current material')}' 
        with '{alternative_material}' for '{product_info.get('Description', 'our product')}'.
        Provide a concise, structured summary:
        1. **Duty Rate:** Typical import duty range for {alternative_material} (e.g., "3.5%-5.0%").
        2. **Suppliers:** Top 3 supplier countries.
        3. **FTAs:** Key trade agreements affecting {alternative_material}.
        """
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=120
        )
        
        ai_response = response.choices[0].message.content.strip()
        parsed_data = parse_external_response(ai_response)
        
        return {
            'found': True, 'duty_rate': parsed_data.get('duty_rate', 'Analysis required'),
            'fta_programs': parsed_data.get('fta_programs', 'Analysis required'),
            'supply_regions': parsed_data.get('supply_regions', 'Analysis required'),
            'cost_estimate': 'Market dependent', 'data_points': 0, 'source': 'Market Intelligence'
        }
        
    except AuthenticationError:
        logger.error("External analysis authentication error. Check API key.")
        return {
            'found': True, 'source': 'System Error', 'duty_rate': 'Auth Error', 
            'fta_programs': 'Invalid API Key', 'supply_regions': 'Service unavailable',
            'cost_estimate': 'N/A', 'data_points': 0
        }
    except APIConnectionError as e:
        logger.error(f"External analysis connection error: {e}")
        return {
            'found': True, 'source': 'System Error', 'duty_rate': 'Connection Failed', 
            'fta_programs': 'Could not connect', 'supply_regions': 'Service unavailable',
            'cost_estimate': 'N/A', 'data_points': 0
        }

def parse_external_response(response_text):
    """
    Extracts full sentences from the external analysis response.
    """
    parsed_data = {}
    try:
        patterns = {
            'duty_rate': r'Duty Rate:\s*(.*)',
            'supply_regions': r'Suppliers:\s*(.*)',
            'fta_programs': r'FTAs:\s*(.*)'
        }
        for key, pattern in patterns.items():
            match = re.search(pattern, response_text, re.IGNORECASE)
            if match:
                parsed_data[key] = match.group(1).strip()
    except Exception as e:
        logger.warning(f"Could not parse external response: {e}")
    return parsed_data

# --- Formatting and Presentation Functions ---

def create_material_analysis(product_info, current_material, alternative_material):
    """
    Creates a clean analysis report, hiding the specific source of external data.
    """
    material_data = get_material_data(alternative_material, product_info)
    
    # The 'ai_section' is removed to keep the output clean and source-agnostic.
    
    return f"""
## 🔬 Material Optimization Analysis
**Product:** {product_info.get('Description', 'N/A')} (HTS: {product_info.get('HTS_Code', 'N/A')})
### Material Comparison
| Factor | Current ({current_material}) | Alternative ({alternative_material}) |
|:---|:---|:---|
| **Duty Rate** | {product_info.get('General_Duty_Rate', 'N/A')} | **{material_data.get('duty_rate', 'N/A')}** |
| **FTA Programs** | {product_info.get('FTA_Program', 'N/A')} | **{material_data.get('fta_programs', 'N/A')}** |
| **Main Suppliers** | {product_info.get('Country_of_Origin', 'N/A')} | **{material_data.get('supply_regions', 'N/A')}** |
| **Cost Estimate** | {product_info.get('Estimated_Landed_Cost', 'N/A')} | **{material_data.get('cost_estimate', 'N/A')}** |
"""