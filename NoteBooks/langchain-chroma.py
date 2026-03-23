from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma
from dotenv import load_dotenv
load_dotenv()


from langchain_core.documents import Document

doc1 = Document(
    page_content="Artificial Intelligence is transforming industries by automating tasks and analyzing large datasets. Machine learning models require significant computational power and data to train effectively.",
    metadata={"category": "Technology", "year": 2023, "source": "tech_blog_01"}
)

doc2 = Document(
    page_content="The Roman Empire fell in 476 AD, marking the end of ancient history in Europe. Political corruption, military overspending, and economic instability were major contributing factors to its decline.",
    metadata={"category": "History", "year": 2020, "source": "history_archive_05"}
)

doc3 = Document(
    page_content="To make sourdough bread, you need an active starter, flour, water, and salt. The fermentation process, which can take 12-24 hours, gives the bread its distinct tangy flavor and chewy texture.",
    metadata={"category": "Cooking", "year": 2022, "source": "recipe_book_12"}
)

doc4 = Document(
    page_content="Quantum entanglement describes a phenomenon where particles remain connected so that the physical properties of one cannot be described independently of the other, regardless of distance.",
    metadata={"category": "Science", "year": 2021, "source": "physics_journal_03"}
)

doc5 = Document(
    page_content="Investing in index funds is a popular strategy for long-term wealth accumulation. It offers broad market diversification, low expense ratios, and typically outperforms actively managed funds over time.",
    metadata={"category": "Finance", "year": 2023, "source": "finance_guide_09"}
)

doc6 = Document(
    page_content="The old lighthouse stood on the cliff, watching over the stormy seas. Its beam cut through the darkness, guiding ships safely away from the jagged rocks below, a silent guardian for centuries.",
    metadata={"category": "Fiction", "year": 2019, "source": "short_story_collection"}
)

# Combine into a list for easy use with LangChain
docs= [doc1, doc2, doc3, doc4, doc5, doc6]


vector_store= Chroma(
    embedding_function=GoogleGenerativeAIEmbeddings(model="gemini-embedding-2-preview"),
    persist_directory='chroma_db',
    collection_name='sample'
)

vector_store.add_documents(docs)

