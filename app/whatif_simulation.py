import logging

logger = logging.getLogger(__name__)

def get_available_countries_for_product(product_description, dataframe):
    if dataframe.empty or not product_description:
        return []

    matches = dataframe[
        dataframe['Description'].str.lower().str.contains(
            product_description.lower(), na=False, regex=False
        )
    ]

    if matches.empty:
        words = product_description.lower().split()[:3]
        for word in words:
            if len(word) > 2:
                matches = dataframe[
                    dataframe['Description'].str.lower().str.contains(word, na=False, regex=False)
                ]
                if not matches.empty:
                    break

    countries = matches['Country_of_Origin'].dropna().unique().tolist()
    return [c.strip() for c in countries if c and c != 'N/A']

def analyze_country_tariff_differences(trade_data, current_product, alternative_country=None):
    if not current_product:
        return "Please search for a product first."

    product_desc = current_product.get('Description', '')
    current_country = current_product.get('Country_of_Origin', '')

    available_countries = get_available_countries_for_product(product_desc, trade_data)
    alternative_countries = [c for c in available_countries if c != current_country]

    if not alternative_countries:
        return create_no_alternatives_found(current_product)

    # If specific country to compare is provided, do detailed analysis
    if alternative_country:
        return analyze_specific_country(trade_data, current_product, alternative_country)

    # Otherwise, return the full list of available alternatives automatically,
    # no request for user input
    return show_available_options(current_product, alternative_countries, trade_data)

def show_available_options(current_product, countries, trade_data):
    product_name = current_product.get('Description', 'Product')
    current_country = current_product.get('Country_of_Origin', 'Current')

    alternatives_info = []
    for country in countries[:5]:  # Limit display to top 5 countries
        alt_data = find_product_from_country(trade_data, current_product, country)
        if alt_data:
            duty_rate = alt_data.get('General_Duty_Rate', 'N/A')
            cost = alt_data.get('Estimated_Landed_Cost', 'N/A')
            alternatives_info.append(f"- **{country}**: Duty {duty_rate}, Cost ${cost}")

    alternatives_text = '\n'.join(alternatives_info) if alternatives_info else "No detailed data available"

    return f"""
## Country Alternatives Available

**Product:** {product_name}  
**Current Source:** {current_country}

### Available Countries ({len(countries)} options)

{alternatives_text}

### How to Use

Use this list to view tariff and cost differences for alternative sourcing countries.

### Current Product Details
- Duty Rate: {current_product.get('General_Duty_Rate', 'N/A')}
- FTA Rate: {current_product.get('Special_Duty_Rate', 'N/A')}
- Estimated Landed Cost: ${current_product.get('Estimated_Landed_Cost', 'N/A')}

*Select a country for detailed comparison through your UI options.*
"""

# Other helper functions remain unchanged:
# analyze_specific_country, find_product_from_country,
# create_detailed_comparison, calculate_duty_difference,
# calculate_cost_difference, create_analysis_summary,
# get_cost_recommendation, create_no_alternatives_found

# Just make sure your UI or front-end calls this analysis endpoint twice:
# — once without alternative_country to get the list of countries
# — then with the selected alternative_country for a detailed comparison
