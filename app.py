import streamlit as st
import requests
import google.generativeai as genai
from pydantic import BaseModel, Field
import json
import plotly.express as px

# ==========================================
# 1. THE DATA SCHEMA DEFINITIONS
# ==========================================
class STP(BaseModel):
    segmentation: str
    targeting: str
    positioning: str

class PESTEL(BaseModel):
    political: str
    economic: str
    social: str
    technological: str
    environmental: str
    legal: str

class SevenPs(BaseModel):
    product: str
    price: str
    place: str
    promotion: str
    people: str
    process: str
    physical_evidence: str

class PorterFiveForces(BaseModel):
    rivalry: str
    buyer_power: str
    supplier_power: str
    substitutes: str
    new_entrants: str

class FunnelMetrics(BaseModel):
    awareness: int = 100
    interest: int
    desire: int
    action: int

class MarketingAnalysis(BaseModel):
    company_name: str
    products: list[str]
    stp: STP
    pestel: PESTEL
    seven_ps: SevenPs
    porter_five: PorterFiveForces
    funnel_metrics: FunnelMetrics

# ==========================================
# 2. THE UTILITY FUNCTIONS
# ==========================================
def scrape_website_data(url: str, jina_token: str) -> str:
    headers = {"Authorization": f"Bearer {jina_token}"} if jina_token else {}
    jina_url = f"https://r.jina.ai/{url}"
    try:
        response = requests.get(jina_url, headers=headers, timeout=20)
        response.raise_for_status()
        return response.text[:15000]
    except Exception as e:
        raise Exception(f"Failed to read the website data: {str(e)}")

def generate_marketing_frameworks(scraped_text: str, gemini_api_key: str) -> dict:
    genai.configure(api_key=gemini_api_key)
    model = genai.GenerativeModel('gemini-1.5-pro')
    
    system_prompt = """
    You are an expert corporate strategist. Analyze the provided website text and extract the required marketing frameworks.
    CRITICAL RULE: Base your analysis STRICTLY on the provided text. Do not guess or hallucinate.
    If a specific factor cannot be inferred, output 'Data not explicitly available'.
    For funnel_metrics, use logical drop-off percentages based on the friction of their business model.
    """
    
    result = model.generate_content(
        f"{system_prompt}\n\nWebsite Content:\n{scraped_text}",
        generation_config=genai.GenerationConfig(
            response_mime_type="application/json",
            response_schema=MarketingAnalysis,
            temperature=0.2,
        ),
    )
    return json.loads(result.text)

# ==========================================
# 3. STREAMLIT USER INTERFACE
# ==========================================
st.set_page_config(page_title="AI Marketing Strategy Analyzer", layout="wide")
st.title("🎯 AI Marketing Strategy Analyzer")
st.write("Paste a company website link below to extract its products and get a deep structural marketing analysis.")

st.sidebar.header("🔑 API Setup")
gemini_key = st.sidebar.text_input("Gemini API Key", type="password")
jina_key = st.sidebar.text_input("Jina AI Token (Optional, but recommended)", type="password")

url_input = st.text_input("🔗 Enter Website URL (e.g., https://example.com):")

if st.button("🚀 Analyze Frameworks"):
    if not gemini_key or not url_input:
        st.error("Please provide both a Gemini API Key and a target Website URL.")
    else:
        with st.spinner("Scraping website and analyzing marketing frameworks... This may take 15-20 seconds."):
            try:
                # 1. Scrape
                scraped_text = scrape_website_data(url_input, jina_key)
                
                # 2. Analyze
                data = generate_marketing_frameworks(scraped_text, gemini_key)
                
                st.success(f"Analysis Complete for {data['company_name']}!")
                
                # 3. Display Results in Columns
                col1, col2 = st.columns([3, 2])
                
                with col1:
                    st.header("📦 Listed Products & Services")
                    for prod in data['products']:
                        st.markdown(f"- {prod}")
                        
                    st.header("🎯 STP Framework")
                    st.subheader("Segmentation")
                    st.write(data['stp']['segmentation'])
                    st.subheader("Targeting")
                    st.write(data['stp']['targeting'])
                    st.subheader("Positioning")
                    st.write(data['stp']['positioning'])

                    st.header("🌍 PESTEL Analysis")
                    for key, val in data['pestel'].items():
                        st.markdown(f"**{key.capitalize()}:** {val}")
                
                with col2:
                    st.header("📊 Marketing Funnel")
                    funnel_data = data['funnel_metrics']
                    # Creating the Plotly Funnel Chart
                    fig = px.funnel(
                        x=list(funnel_data.values()),
                        y=[k.capitalize() for k in funnel_data.keys()],
                        labels={'x': 'Conversion Scale', 'y': 'Funnel Stage'}
                    )
                    st.plotly_chart(fig, use_container_width=True)
                    
                    st.header("🏢 Porter's 5 Forces")
                    for key, val in data['porter_five'].items():
                        st.markdown(f"**{key.replace('_', ' ').title()}:** {val}")

                    st.header("📣 The 7 P's Matrix")
                    for key, val in data['seven_ps'].items():
                        st.markdown(f"**{key.replace('_', ' ').title()}:** {val}")
                        
            except Exception as e:
                st.error(f"Error during analysis: {str(e)}")
