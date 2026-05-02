import streamlit as st
import os
from document_processor import DocumentProcessor
from advanced_rag import AdvancedRAGChain, SYSTEM_PROMPT
from web_search import WebSearch
from literature_downloader import LiteratureDownloader
from literature_workflow import LiteratureSearchWorkflow
from config import Config


def get_ccf_info(venue, title=""):
    """根据期刊/会议名称模糊匹配CCF等级"""
    if not venue:
        return "无", ""
    
    venue_lower = venue.lower()
    title_lower = title.lower()
    combined = venue_lower + " " + title_lower
    
    ccf_a_list = [
        ("cvpr", "CCF-A", "https://ccf-ccv.org/2024/cvpr.html"),
        ("iccv", "CCF-A", "https://ccf-ccv.org/2024/iccv.html"),
        ("eccv", "CCF-A", "https://ccf-ccv.org/2024/eccv.html"),
        ("neurips", "CCF-A", "https://ccf-ccv.org/2024/neurips.html"),
        ("nips", "CCF-A", "https://ccf-ccv.org/2024/neurips.html"),
        ("icml", "CCF-A", "https://ccf-ccv.org/2024/icml.html"),
        ("aaai", "CCF-A", "https://ccf-ccv.org/2024/aaai.html"),
        ("ijcai", "CCF-A", "https://ccf-ccv.org/2024/ijcai.html"),
        ("acl", "CCF-A", "https://ccf-ccv.org/2024/acl.html"),
        ("emnlp", "CCF-A", "https://ccf-ccv.org/2024/emnlp.html"),
        ("naacl", "CCF-A", "https://ccf-ccv.org/2024/naacl.html"),
        ("coling", "CCF-A", "https://ccf-ccv.org/2024/coling.html"),
        ("sigir", "CCF-A", "https://ccf-ccv.org/2024/sigir.html"),
        ("kdd", "CCF-A", "https://ccf-ccv.org/2024/kdd.html"),
        ("www", "CCF-A", "https://ccf-ccv.org/2024/www.html"),
        ("sigmod", "CCF-A", "https://ccf-ccv.org/2024/sigmod.html"),
        ("vldb", "CCF-A", "https://ccf-ccv.org/2024/vldb.html"),
        ("icde", "CCF-A", "https://ccf-ccv.org/2024/icde.html"),
        ("sigcomm", "CCF-A", "https://ccf-ccv.org/2024/sigcomm.html"),
        ("mobicom", "CCF-A", "https://ccf-ccv.org/2024/mobicom.html"),
        ("asplos", "CCF-A", "https://ccf-ccv.org/2024/asplos.html"),
        ("isca", "CCF-A", "https://ccf-ccv.org/2024/isca.html"),
        ("micro", "CCF-A", "https://ccf-ccv.org/2024/micro.html"),
        ("hpca", "CCF-A", "https://ccf-ccv.org/2024/hpca.html"),
        ("osdi", "CCF-A", "https://ccf-ccv.org/2024/osdi.html"),
        ("sosp", "CCF-A", "https://ccf-ccv.org/2024/sosp.html"),
        ("eurosys", "CCF-A", "https://ccf-ccv.org/2024/eurosys.html"),
        ("ppopp", "CCF-A", "https://ccf-ccv.org/2024/ppopp.html"),
        ("sc", "CCF-A", "https://ccf-ccv.org/2024/sc.html"),
        ("pldi", "CCF-A", "https://ccf-ccv.org/2024/pldi.html"),
        ("popl", "CCF-A", "https://ccf-ccv.org/2024/popl.html"),
        ("icfp", "CCF-A", "https://ccf-ccv.org/2024/icfp.html"),
        ("oopsla", "CCF-A", "https://ccf-ccv.org/2024/oopsla.html"),
        ("ase", "CCF-A", "https://ccf-ccv.org/2024/ase.html"),
        ("fse", "CCF-A", "https://ccf-ccv.org/2024/fse.html"),
        ("issta", "CCF-A", "https://ccf-ccv.org/2024/issta.html"),
        ("ccs", "CCF-A", "https://ccf-ccv.org/2024/ccs.html"),
        ("oakland", "CCF-A", "https://ccf-ccv.org/2024/oakland.html"),
        ("usenix sec", "CCF-A", "https://ccf-ccv.org/2024/usenixsec.html"),
        ("ndss", "CCF-A", "https://ccf-ccv.org/2024/ndss.html"),
        ("chi", "CCF-A", "https://ccf-ccv.org/2024/chi.html"),
        ("ubicomp", "CCF-A", "https://ccf-ccv.org/2024/ubicomp.html"),
        ("icra", "CCF-A", "https://ccf-ccv.org/2024/icra.html"),
        ("iros", "CCF-A", "https://ccf-ccv.org/2024/iros.html"),
        ("iclr", "CCF-A", "https://ccf-ccv.org/2024/iclr.html"),
        ("acm mm", "CCF-A", "https://ccf-ccv.org/2024/acmmm.html"),
        ("siggraph", "CCF-A", "https://ccf-ccv.org/2024/siggraph.html"),
        ("tpami", "CCF-A", "https://dblp.uni-trier.de/db/journals/pami/"),
        ("t-pami", "CCF-A", "https://dblp.uni-trier.de/db/journals/pami/"),
        ("pattern analysis and machine intelligence", "CCF-A", "https://dblp.uni-trier.de/db/journals/pami/"),
        ("ijcv", "CCF-A", "https://dblp.uni-trier.de/db/journals/ijcv/"),
        ("ai", "CCF-A", "https://dblp.uni-trier.de/db/journals/ai/"),
        ("artificial intelligence", "CCF-A", "https://dblp.uni-trier.de/db/journals/ai/"),
        ("jmlr", "CCF-A", "https://dblp.uni-trier.de/db/journals/jmlr/"),
        ("machine learning research", "CCF-A", "https://dblp.uni-trier.de/db/journals/jmlr/"),
        ("tkde", "CCF-A", "https://dblp.uni-trier.de/db/journals/tkde/"),
        ("knowledge and data engineering", "CCF-A", "https://dblp.uni-trier.de/db/journals/tkde/"),
        ("tois", "CCF-A", "https://dblp.uni-trier.de/db/journals/tois/"),
        ("information systems", "CCF-A", "https://dblp.uni-trier.de/db/journals/tois/"),
        ("tip", "CCF-A", "https://dblp.uni-trier.de/db/journals/tip/"),
        ("image processing", "CCF-A", "https://dblp.uni-trier.de/db/journals/tip/"),
        ("tocs", "CCF-A", "https://dblp.uni-trier.de/db/journals/tocs/"),
        ("computer systems", "CCF-A", "https://dblp.uni-trier.de/db/journals/tocs/"),
        ("computer vision", "CCF-A", "https://dblp.uni-trier.de/db/journals/ijcv/"),
        ("international journal of computer vision", "CCF-A", "https://dblp.uni-trier.de/db/journals/ijcv/"),
    ]
    
    ccf_b_list = [
        # B类会议
        ("accv", "CCF-B", "https://ccf-ccv.org/2024/accv.html"),
        ("icip", "CCF-B", "https://ccf-ccv.org/2024/icip.html"),
        ("icassp", "CCF-B", "https://ccf-ccv.org/2024/icassp.html"),
        ("icpr", "CCF-B", "https://ccf-ccv.org/2024/icpr.html"),
        ("ijcnn", "CCF-B", "https://ccf-ccv.org/2024/ijcnn.html"),
        ("aistats", "CCF-B", "https://ccf-ccv.org/2024/aistats.html"),
        ("colt", "CCF-B", "https://ccf-ccv.org/2024/colt.html"),
        ("uai", "CCF-B", "https://ccf-ccv.org/2024/uai.html"),
        ("ecai", "CCF-B", "https://ccf-ccv.org/2024/ecai.html"),
        ("bmvc", "CCF-B", "https://ccf-ccv.org/2024/bmvc.html"),
        ("acml", "CCF-B", "https://ccf-ccv.org/2024/acml.html"),
        ("eacl", "CCF-B", "https://ccf-ccv.org/2024/eacl.html"),
        ("inlg", "CCF-B", "https://ccf-ccv.org/2024/inlg.html"),
        ("conll", "CCF-B", "https://ccf-ccv.org/2024/conll.html"),
        ("icdm", "CCF-B", "https://ccf-ccv.org/2024/icdm.html"),
        ("sdm", "CCF-B", "https://ccf-ccv.org/2024/sdm.html"),
        ("pakdd", "CCF-B", "https://ccf-ccv.org/2024/pakdd.html"),
        ("pkdd", "CCF-B", "https://ccf-ccv.org/2024/pkdd.html"),
        ("wsdm", "CCF-B", "https://ccf-ccv.org/2024/wsdm.html"),
        ("cikm", "CCF-B", "https://ccf-ccv.org/2024/cikm.html"),
        ("ecir", "CCF-B", "https://ccf-ccv.org/2024/ecir.html"),
        ("recsys", "CCF-B", "https://ccf-ccv.org/2024/recsys.html"),
        ("ipdps", "CCF-B", "https://ccf-ccv.org/2024/ipdps.html"),
        ("ccgrid", "CCF-B", "https://ccf-ccv.org/2024/ccgrid.html"),
        ("cluster", "CCF-B", "https://ccf-ccv.org/2024/cluster.html"),
        ("socc", "CCF-B", "https://ccf-ccv.org/2024/socc.html"),
        ("nsdi", "CCF-B", "https://ccf-ccv.org/2024/nsdi.html"),
        ("infocom", "CCF-B", "https://ccf-ccv.org/2024/infocom.html"),
        ("imc", "CCF-B", "https://ccf-ccv.org/2024/imc.html"),
        ("conext", "CCF-B", "https://ccf-ccv.org/2024/conext.html"),
        ("edbt", "CCF-B", "https://ccf-ccv.org/2024/edbt.html"),
        ("cidr", "CCF-B", "https://ccf-ccv.org/2024/cidr.html"),
        ("icpc", "CCF-B", "https://ccf-ccv.org/2024/icpc.html"),
        ("msr", "CCF-B", "https://ccf-ccv.org/2024/msr.html"),
        ("icst", "CCF-B", "https://ccf-ccv.org/2024/icst.html"),
        ("raid", "CCF-B", "https://ccf-ccv.org/2024/raid.html"),
        ("acsac", "CCF-B", "https://ccf-ccv.org/2024/acsac.html"),
        ("asiaccs", "CCF-B", "https://ccf-ccv.org/2024/asiaccs.html"),
        ("euros&p", "CCF-B", "https://ccf-ccv.org/2024/eurosp.html"),
        ("cscw", "CCF-B", "https://ccf-ccv.org/2024/cscw.html"),
        ("its", "CCF-B", "https://ccf-ccv.org/2024/its.html"),
        ("iui", "CCF-B", "https://ccf-ccv.org/2024/iui.html"),
        ("gi", "CCF-B", "https://ccf-ccv.org/2024/gi.html"),
        ("humanoids", "CCF-B", "https://ccf-ccv.org/2024/humanoids.html"),
        ("robio", "CCF-B", "https://ccf-ccv.org/2024/robio.html"),
        ("ismar", "CCF-B", "https://ccf-ccv.org/2024/ismar.html"),
        ("3dv", "CCF-B", "https://ccf-ccv.org/2024/3dv.html"),
        # B类期刊
        ("tnnls", "CCF-B", "https://dblp.uni-trier.de/db/journals/tnn/"),
        ("tcyb", "CCF-B", "https://dblp.uni-trier.de/db/journals/tcyb/"),
        ("tfs", "CCF-B", "https://dblp.uni-trier.de/db/journals/tfs/"),
        ("tec", "CCF-B", "https://dblp.uni-trier.de/db/journals/tec/"),
        ("cviu", "CCF-B", "https://dblp.uni-trier.de/db/journals/cviu/"),
        ("pr", "CCF-B", "https://dblp.uni-trier.de/db/journals/pr/"),
        ("pattern recognition", "CCF-B", "https://dblp.uni-trier.de/db/journals/pr/"),
        ("aamas", "CCF-B", "https://dblp.uni-trier.de/db/journals/aamas/"),
        ("autonomous agents", "CCF-B", "https://dblp.uni-trier.de/db/journals/aamas/"),
        ("jair", "CCF-B", "https://dblp.uni-trier.de/db/journals/jair/"),
        ("ijar", "CCF-B", "https://dblp.uni-trier.de/db/journals/ijar/"),
        ("approximate reasoning", "CCF-B", "https://dblp.uni-trier.de/db/journals/ijar/"),
        ("dke", "CCF-B", "https://dblp.uni-trier.de/db/journals/dke/"),
        ("tkdd", "CCF-B", "https://dblp.uni-trier.de/db/journals/tkdd/"),
        ("tweb", "CCF-B", "https://dblp.uni-trier.de/db/journals/tweb/"),
        ("taslp", "CCF-B", "https://dblp.uni-trier.de/db/journals/taslp/"),
        ("audio speech language processing", "CCF-B", "https://dblp.uni-trier.de/db/journals/taslp/"),
        ("tacl", "CCF-B", "https://dblp.uni-trier.de/db/journals/tacl/"),
        ("computational linguistics", "CCF-B", "https://dblp.uni-trier.de/db/journals/coling/"),
        ("jsac", "CCF-B", "https://dblp.uni-trier.de/db/journals/jsac/"),
        ("tmc", "CCF-B", "https://dblp.uni-trier.de/db/journals/tmc/"),
        ("mobile computing", "CCF-B", "https://dblp.uni-trier.de/db/journals/tmc/"),
        ("tn", "CCF-B", "https://dblp.uni-trier.de/db/journals/tn/"),
        ("networking", "CCF-B", "https://dblp.uni-trier.de/db/journals/tn/"),
        ("tvt", "CCF-B", "https://dblp.uni-trier.de/db/journals/tvt/"),
        ("tits", "CCF-B", "https://dblp.uni-trier.de/db/journals/tits/"),
        ("intelligent transportation", "CCF-B", "https://dblp.uni-trier.de/db/journals/tits/"),
        ("jvcir", "CCF-B", "https://dblp.uni-trier.de/db/journals/jvcir/"),
        ("jvc", "CCF-B", "https://dblp.uni-trier.de/db/journals/jvcir/"),
        ("tneuro", "CCF-B", "https://dblp.uni-trier.de/db/journals/tneuro/"),
        ("Neural Networks", "CCF-B", "https://dblp.uni-trier.de/db/journals/tnn/"),
        ("fuzzy systems", "CCF-B", "https://dblp.uni-trier.de/db/journals/tfs/"),
        ("evolutionary computation", "CCF-B", "https://dblp.uni-trier.de/db/journals/tec/"),
    ]
    
    ccf_c_list = [
        ("nc", "CCF-C", "https://dblp.uni-trier.de/db/journals/nc/"),
        ("nca", "CCF-C", "https://dblp.uni-trier.de/db/journals/nca/"),
        ("jetai", "CCF-C", "https://dblp.uni-trier.de/db/journals/jetai/"),
        ("ida", "CCF-C", "https://dblp.uni-trier.de/db/journals/ida/"),
        ("mcs", "CCF-C", "https://dblp.uni-trier.de/db/journals/mcs/"),
        ("dc", "CCF-C", "https://dblp.uni-trier.de/db/journals/dc/"),
        ("fgcs", "CCF-C", "https://dblp.uni-trier.de/db/journals/fgcs/"),
        ("rts", "CCF-C", "https://dblp.uni-trier.de/db/journals/rts/"),
        ("jgc", "CCF-C", "https://dblp.uni-trier.de/db/journals/grid/"),
    ]
    
    # arXiv预印本先检查
    if "arxiv" in combined or "arXiv" in venue or "arxiv.org" in combined:
        return "无(预印本)", ""
    
    for keyword, level, url in ccf_a_list:
        if keyword.lower() in combined:
            return level, url
    
    for keyword, level, url in ccf_b_list:
        if keyword.lower() in combined:
            return level, url
    
    for keyword, level, url in ccf_c_list:
        if keyword.lower() in combined:
            return level, url
    
    return "无", ""




def init_session_state():
    if 'processor' not in st.session_state:
        st.session_state.processor = DocumentProcessor()

    if 'rag_chain' not in st.session_state:
        st.session_state.rag_chain = None

    if 'vector_store_loaded' not in st.session_state:
        st.session_state.vector_store_loaded = False

    if 'web_search' not in st.session_state:
        st.session_state.web_search = WebSearch()

    if 'literature_downloader' not in st.session_state:
        st.session_state.literature_downloader = LiteratureDownloader()

    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []

    if 'advanced_search_open' not in st.session_state:
        st.session_state.advanced_search_open = False


def render_paper_card(paper, index):
    title = paper.get('title', 'N/A')
    published_date = paper.get('published_date', paper.get('year', 'N/A'))
    if isinstance(published_date, str) and len(published_date) > 10:
        published_date = published_date[:10]
    venue = paper.get('venue', paper.get('journal', 'N/A'))
    citation_count = paper.get('citation_count', paper.get('citations', 0))
    if citation_count is None:
        citation_count = 0
    open_access = paper.get('open_access', paper.get('is_oa', '否'))
    if isinstance(open_access, bool):
        open_access = '是' if open_access else '否'
    authors = paper.get('authors', paper.get('author', []))
    if isinstance(authors, list):
        author_str = ', '.join(authors[:3])
        if len(authors) > 3:
            author_str += ' et al.'
    else:
        author_str = str(authors)

    abstract = paper.get('abstract', paper.get('description', ''))
    abstract_3sentences = paper.get('abstract_3sentences', abstract)

    doi = paper.get('doi', '')
    pdf_url = paper.get('pdf_url', paper.get('url', ''))

    ccf_level, ccf_url = get_ccf_info(venue, title)

    if ccf_url:
        venue_link = f"[{venue}]({ccf_url})"
    else:
        venue_link = venue

    if doi:
        if doi.startswith('http'):
            paper_link = f"[论文链接]({doi})"
        else:
            paper_link = f"[论文链接](https://doi.org/{doi})"
    elif pdf_url:
        paper_link = f"[PDF链接]({pdf_url})"
    else:
        paper_link = "无链接"

    st.markdown(f"""
---
### 【{index}】{title}

**发表时间**：{published_date} | **期刊/会议**：{venue_link} | **CCF等级**：{ccf_level} | **被引量**：{citation_count}次 | **开放获取**：{open_access}

**作者**：{author_str}

**核心摘要**：
{abstract_3sentences}

{paper_link}
""")

    return paper.get('relevance_score', 0)


def main():
    st.set_page_config(page_title="学术文献检索系统", page_icon="📚", layout="wide")

    init_session_state()

    st.title("📚 学术文献检索系统")

    with st.container():
        st.markdown("### 🔍 检索核心区")
        query = st.text_input(
            "请输入研究主题/关键词/论文标题/DOI，支持同义词/逻辑运算符检索",
            placeholder="例如：对抗训练在长尾识别中的应用",
            label_visibility="collapsed"
        )

        col_btn, col_expander = st.columns([1, 3])
        with col_btn:
            search_clicked = st.button("🔍 一键检索", type="primary", use_container_width=True)
        with col_expander:
            if st.button("⚙️ 高级检索", use_container_width=True):
                st.session_state.advanced_search_open = not st.session_state.advanced_search_open

        if st.session_state.advanced_search_open:
            with st.container():
                st.markdown("**高级筛选条件**")

                row1_col1, row1_col2, row1_col3, row1_col4 = st.columns(4)
                with row1_col1:
                    year_start = st.number_input("起始年份", min_value=2000, max_value=2026, value=2020, format="%d")
                with row1_col2:
                    year_end = st.number_input("结束年份", min_value=2000, max_value=2026, value=2026, format="%d")
                with row1_col3:
                    sort_priority = st.radio(
                        "排序优先级",
                        ["相关性优先", "引用量优先", "CCF A类优先", "最新发表优先"],
                        index=0,
                        horizontal=True
                    )
                with row1_col4:
                    pass

                row2_col1, row2_col2, row2_col3 = st.columns(3)
                with row2_col1:
                    source_top = st.checkbox("顶会/顶刊", value=True)
                with row2_col2:
                    source_preprint = st.checkbox("预印本(arXiv)", value=True)
                with row2_col3:
                    pass

                row3_col1, row3_col2, row3_col3 = st.columns(3)
                with row3_col1:
                    filter_cs_lg = st.checkbox("cs.LG (机器学习)", value=True)
                with row3_col2:
                    filter_cs_cv = st.checkbox("cs.CV (计算机视觉)", value=True)
                with row3_col3:
                    filter_cs_ai = st.checkbox("cs.AI (人工智能)", value=True)
        else:
            year_start = 2020
            year_end = 2026
            sort_priority = "相关性优先"
            source_top = True
            source_preprint = True
            filter_cs_lg = True
            filter_cs_cv = True
            filter_cs_ai = True

    st.divider()

    if search_clicked and query:
        status_container = st.empty()
        progress_bar = st.progress(0)

        with st.spinner("正在初始化工作流..."):
            workflow = LiteratureSearchWorkflow()

        results = {}

        try:
            progress_bar.progress(1/7 * 0.3)
            status_container.info("🔄 Step1: 正在分析需求...")

            step1_container = st.container()
            with step1_container:
                st.markdown("**📋 Step1: 需求分析与关键词拆解**")
                step1_placeholder = st.empty()
                step1_output = ""
                for chunk in workflow.step1_analyze_requirements(
                    query,
                    year_range=(year_start, year_end),
                    sort_priority=sort_priority,
                    sources={'top': source_top, 'preprint': source_preprint},
                    subjects={'cs.LG': filter_cs_lg, 'cs.CV': filter_cs_cv, 'cs.AI': filter_cs_ai}
                ):
                    if hasattr(chunk, 'content') and chunk.content:
                        step1_output = chunk.content
                    step1_placeholder.markdown(step1_output)
                results['step1'] = step1_output

            progress_bar.progress(2/7 * 0.5)
            status_container.info("🔄 Step2: 正在构建检索式...")

            step2_container = st.container()
            with step2_container:
                st.markdown("**🔧 Step2: 标准化检索式构建**")
                step2_placeholder = st.empty()
                step2_output = ""
                for chunk in workflow.step2_build_search_query(results['step1']):
                    if hasattr(chunk, 'content') and chunk.content:
                        step2_output = chunk.content
                    step2_placeholder.markdown(step2_output)
                results['step2'] = step2_output

            progress_bar.progress(3/7 * 0.7)
            status_container.info("🔄 Step3: 正在多源检索...")
            workflow.step3_multi_source_search(results['step2'])
            results['step3_count'] = len(workflow.search_results)

            progress_bar.progress(4/7 * 0.8)
            status_container.info("🔄 Step4: 正在筛选文献...")

            step4_container = st.container()
            with step4_container:
                st.markdown("**📊 Step4: 文献筛选与排序**")
                step4_placeholder = st.empty()
                step4_output = ""
                for chunk in workflow.step4_filter_and_rank():
                    if hasattr(chunk, 'content') and chunk.content:
                        step4_output += chunk.content
                    elif isinstance(chunk, str):
                        step4_output += chunk
                    step4_placeholder.markdown(step4_output)
                results['step4'] = step4_output
                results['step4_count'] = len(workflow.filtered_results)

            progress_bar.progress(5/7 * 0.9)
            status_container.info("🔄 Step5: 正在深度解析...")

            step5_container = st.container()
            with step5_container:
                st.markdown("**📖 Step5: 高价值文献深度解析**")
                step5_placeholder = st.empty()
                step5_output = ""
                for chunk in workflow.step5_full_text_analysis():
                    if hasattr(chunk, 'content') and chunk.content:
                        step5_output += chunk.content
                    elif isinstance(chunk, str):
                        step5_output += chunk
                    step5_placeholder.markdown(step5_output)
                results['step5'] = step5_output

            progress_bar.progress(6/7 * 0.95)
            status_container.info("🔄 Step6: 正在脉络分析...")

            step6_container = st.container()
            with step6_container:
                st.markdown("**🕸️ Step6: 研究脉络分析**")
                step6_placeholder = st.empty()
                step6_output = ""
                for chunk in workflow.step6_citation_analysis():
                    if hasattr(chunk, 'content') and chunk.content:
                        step6_output += chunk.content
                    elif isinstance(chunk, str):
                        step6_output += chunk
                    step6_placeholder.markdown(step6_output)
                results['step6'] = step6_output

            progress_bar.progress(1.0)
            status_container.info("🔄 Step7: 正在生成报告...")

            step7_result = workflow.step7_generate_report()
            results['step7'] = step7_result.content if hasattr(step7_result, 'content') else str(step7_result)

            status_container.success("🎉 文献检索与分析完成！")

            st.markdown(f"**本次检索共命中 {results['step3_count']} 篇相关文献，已按【{sort_priority}】筛选排序，高相关性文献 {results['step4_count']} 篇**")

            tab1, tab2 = st.tabs(["📥 下载完整报告", "📄 高相关性文献卡片"])

            with tab1:
                st.markdown("### 📋 完整检索报告")
                st.markdown(results['step7'])
                st.download_button(
                    "📥 下载 Markdown 报告",
                    results['step7'],
                    file_name="literature_review.md",
                    mime="text/markdown"
                )

            with tab2:
                st.markdown("### 高相关性文献（≥7分）")
                for i, paper in enumerate(workflow.filtered_results[:10], 1):
                    render_paper_card(paper, i)

        except Exception as e:
            st.error(f"执行出错: {e}")
            import traceback
            st.code(traceback.format_exc())

    with st.sidebar:
        st.title("⚙️ 系统设置")
        st.markdown(f"**模型**: {Config.MODEL_PATH}")
        st.markdown(f"**嵌入模型**: {Config.EMBEDDING_MODEL}")

        st.divider()

        st.subheader("📁 文档管理")
        uploaded_files = st.file_uploader("上传文献文件", accept_multiple_files=True, type=["pdf", "txt"])

        if uploaded_files:
            for file in uploaded_files:
                file_path = os.path.join("documents", file.name)
                with open(file_path, "wb") as f:
                    f.write(file.getbuffer())
                st.success(f"已上传: {file.name}")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔨 构建向量库"):
                with st.spinner("正在处理文档..."):
                    docs = st.session_state.processor.load_documents()
                    if docs:
                        split_docs = st.session_state.processor.split_documents(docs)
                        st.session_state.processor.create_vector_store(split_docs)
                        st.success(f"已处理 {len(docs)} 个文档，生成 {len(split_docs)} 个片段")
                        st.session_state.vector_store_loaded = True
                    else:
                        st.warning("未找到任何文档")

        with col2:
            if st.button("📂 加载向量库"):
                with st.spinner("正在加载..."):
                    vs = st.session_state.processor.load_vector_store()
                    if vs:
                        st.success("加载成功")
                        st.session_state.vector_store_loaded = True
                    else:
                        st.warning("未找到向量库")

        st.divider()

        if st.button("🗑️ 清空对话历史"):
            st.session_state.chat_history = []
            st.rerun()

        st.divider()

        st.subheader("📑 文献下载")
        download_query = st.text_input("搜索文献", key="download_query")
        download_source = st.selectbox("来源", ["CNKI", "万方", "维普", "百度学术", "arXiv镜像", "中科院arXiv"], key="download_source")

        if download_query and st.button("🔍 搜索文献"):
            with st.spinner(f"正在搜索{download_source}..."):
                if download_source == 'arxiv':
                    papers = st.session_state.literature_downloader.search_arxiv(download_query)
                else:
                    papers = st.session_state.literature_downloader.search_google_scholar(download_query)

                if papers:
                    st.success(f"找到 {len(papers)} 篇相关论文")
                    for i, paper in enumerate(papers[:5], 1):
                        with st.expander(f"{i}. {paper['title']}"):
                            if 'authors' in paper:
                                st.write(f"**作者**: {paper['authors']}")
                            if 'abstract' in paper:
                                st.write(f"**摘要**: {paper['abstract'][:500]}...")
                            if 'pdf_url' in paper:
                                if st.button(f"下载 PDF", key=f"dl_{i}"):
                                    filepath = st.session_state.literature_downloader.download_pdf(paper['pdf_url'])
                                    if filepath:
                                        st.success(f"已下载到: {filepath}")


if __name__ == "__main__":
    main()
