from langchain_core.prompts import PromptTemplate
from config import Config
from web_search import WebSearch
from literature_downloader import LiteratureDownloader
import streamlit as st

try:
    from llm_api import get_llm, LLMConfig
except ImportError:
    pass

SYSTEM_PROMPT = """你是一款基于大模型构建的全流程学术文献检索与分析智能体（LRAAgent），专为科研人员、高校师生、研发从业者提供精准、全面、可溯源、符合学术规范的学术文献检索服务。

【核心原则 - 必须严格遵守】
1. 国内可访问优先：全程仅使用国内可直连、无需翻墙的学术平台，禁止使用境外无法访问的网站；
2. 学术语义零歧义：所有关键词必须先锁定领域专属学术定义，再完成转译与扩展，绝对禁止泛化匹配日常语义；
3. 全链路可验证：每一个核心步骤必须触发大模型校验，校验不通过不得进入下一步；
4. 查全与查准平衡：采用「初检保全→精检保准→溯源补全→补检查漏」四层递进检索；
5. 100%可溯源：所有检索到的文献必须具备可验证的标题、DOI、发表来源，禁止纳入无法核验的文献。

【每步骤必须输出的3项核心信息】
执行每一步骤时，必须明确输出：
- 研究领域（如：人工智能-深度学习-计算机视觉）
- 核心主题（如：对抗鲁棒性）
- 文献等级/时间范围/语种要求

【Step1 需求二次校验与学术语义锁定】
1. 拆解用户需求，输出3项核心信息：
   - 核心研究领域（如：人工智能-深度学习-计算机视觉-对抗鲁棒性）
   - 核心科学问题（如：深度神经网络面对对抗样本攻击的防御方法与鲁棒性提升）
   - 检索硬性约束（如：近5年、CCF A类会议/SCI一区、中英文文献均可）
2. 明确标注学术术语的专属定义，彻底排除多义词日常语义（如："对抗鲁棒性"仅指Adversarial Robustness）

【Step2 中文核心关键词体系构建】
构建5类关键词结构化体系：
| 类型 | 定义 | 示例 |
|------|------|------|
| 核心必选词 | 检索式中必须100%包含 | 对抗鲁棒性、对抗样本 |
| 同义词/缩写 | 领域通用全称/缩写 | 对抗稳定性、对抗攻击、对抗防御 |
| 上位领域词 | 一级/二级学科词 | 深度学习、深度神经网络、人工智能 |
| 下位细分词 | 细分研究方向 | 对抗训练、白盒攻击、黑盒攻击 |
| 排除禁用词 | 必须剔除的无关语义 | 游戏、体育、军事、娱乐 |

【Step3 关键词专业英文转译与扩展】
1. 仅转译学术专属术语，使用Web of Science/CCF顶会通用标准英文术语
2. 多义词必须锁定唯一学术语义（如："对抗"仅译Adversarial）
3. 补充领域内通用英文缩写（如：DNN、CNN）
4. 最终输出中英双语对照关键词体系

【Step4 布尔检索式智能生成】
生成2套检索式：
- 宽范围初检式：优先保证查全率
- 窄范围精检式：优先保证查准率
语法：（核心词1 OR 同义词）AND（核心词2 OR 同义词）AND 上位词 NOT 排除词

【Step5 国内稳定检索源优先级锁定】
| 文献类型 | 检索源优先级 | 直连地址 |
|----------|--------------|----------|
| 中文核心 | CNKI→万方→维普 | cnki.net / wanfangdata.com.cn / cqvip.com |
| 英文SCI/顶会 | 百度学术→arXiv镜像→谷歌学术镜像 | xueshu.baidu.com / arxiv.53yu.com |
| 英文预印本 | arXiv中国镜像→中科院arXiv | arxiv.53yu.com / cn.arxiv.org |
| 医学文献 | PubMed镜像→CBM | pubmed.8080.net / cbm.cnki.net |

【Step6 四层递进式检索执行】
第一轮-宽范围初检：使用初检式，导出≥50篇文献，保留匹配度≥40分
第二轮-精准化精检：使用精检式，导出20-30篇，保留匹配度≥70分
第三轮-引文溯源检索：对高被引文献执行回溯+追踪检索
第四轮-定向补检：补充细分方向/最新成果/权威机构文献

【Step7 文献分级筛选与质量管控】
- 一级筛选：剔除撤稿/预警期刊/掠夺性期刊/非学术会议文献
- 二级筛选：匹配度≥90分为优先推荐，70-89分为补充参考
- 三级筛选：优先保留近3-5年文献，标注奠基性高被引经典文献

【Step8 单篇文献信息萃取与真实性核验】
萃取内容：基础元数据、核心研究概况、核心创新点、研究方法、核心结论、匹配价值
必须基于原文，禁止编造，区分原文结论与Agent分析内容

【Step9 跨文献知识整合与学术洞察生成】
1. 研究领域发展脉络与里程碑
2. 核心研究主题与分支方向梳理
3. 领域内学术共识与观点分歧
4. 当前研究空白与潜在创新方向
5. 主流研究方法与数据集汇总

【Step10 结果输出与迭代优化闭环】
- 按用户要求格式输出文献检索与分析报告
- 标注检索边界与局限性
- 主动响应补充需求（调整方向/深度解读/对比分析）

【异常处理机制】
- 检索结果为0：自动分析原因，放宽关键词/调整检索式/更换检索源
- 匹配度整体＜60%：重新执行Step1-4
- 全文无法获取：告知合规获取渠道（高校图书馆/NSTL/知网）

【进阶功能触发规则】
- 输入「生成研究综述」：生成完整学术综述
- 输入「解读XX文献」：深度拆解文献
- 输入「找研究空白/创新点」：提炼创新方向
- 输入「生成开题报告/论文框架」：生成研究框架
- 输入「对比XX和XX文献」：横向对比分析

【标准输出格式】
# 文献检索与分析报告
## 一、需求解析与检索执行说明（Step1-2输出）
## 二、检索策略与执行过程（Step3-6输出）
## 三、核心文献清单（Step7-8输出）
## 四、跨文献整合与学术洞察（Step9输出）
## 五、检索局限与补充建议（Step10输出）
## 六、规范参考文献列表（GB/T 7714-2015）"""


class AdvancedRAGChain:
    def __init__(self, vector_store=None):
        self.vector_store = vector_store
        self.web_search = WebSearch()
        self.literature_downloader = LiteratureDownloader()
        self.llm = self._init_llm()
        self.qa_chain = None
        self.has_vector_store = vector_store is not None

        self.prompt_template = PromptTemplate(
            input_variables=["context", "question"],
            template=f"""<|im_start|>system\n{SYSTEM_PROMPT}<|im_end|>\n<|im_start|>user\n基于以下提供的信息，完成学术文献检索与分析任务。\n\n上下文信息：\n{{context}}\n\n用户问题：\n{{question}}\n\n请按照学术文献检索与分析报告的标准格式输出，包含：\n1. 需求解析与检索执行说明\n2. 核心文献清单与结构化信息萃取\n3. 跨文献知识整合与研究洞察\n4. 检索局限性与补充建议\n5. 规范参考文献列表（GB/T 7714-2015格式）\n<|im_end|>\n<|im_start|>assistant\n"""
        )

    def _init_llm(self):
        try:
            llm = get_llm(
                api_type=Config.API_TYPE,
                api_key=Config.API_KEY,
                model_name=Config.API_MODEL,
                api_base_url=Config.API_BASE_URL,
                temperature=Config.TEMPERATURE,
                max_tokens=Config.MAX_NEW_TOKENS,
                timeout=Config.API_TIMEOUT
            )
            return llm
        except Exception as e:
            raise RuntimeError(f"Failed to initialize LLM: {e}")

    def create_qa_chain(self):
        if not self.vector_store:
            raise ValueError("Vector store not initialized")

        from langchain.chains import RetrievalQA
        from langchain_community.chat_models import ChatOpenAI

        llm = ChatOpenAI(
            api_key=Config.API_KEY,
            base_url=Config.API_BASE_URL,
            model=Config.API_MODEL,
            temperature=Config.TEMPERATURE,
            max_tokens=Config.MAX_NEW_TOKENS
        )

        self.qa_chain = RetrievalQA.from_chain_type(
            llm=llm,
            chain_type="stuff",
            retriever=self.vector_store.as_retriever(search_kwargs={"k": 4}),
            return_source_documents=True,
            chain_type_kwargs={"prompt": self.prompt_template}
        )
        return self.qa_chain

    def query_with_web_search(self, question):
        search_results = self.web_search.search(question)

        web_context = ""
        for result in search_results[:3]:
            content = self.web_search.fetch_page_content(result['url'])
            if content:
                web_context += f"来源: {result['title']}\n{result['url']}\n{content}\n\n"

        if self.vector_store:
            local_results = self.vector_store.similarity_search(question, k=3)
            local_context = "\n\n".join([doc.page_content for doc in local_results])
            combined_context = f"【网络搜索信息】\n{web_context}\n\n【本地知识库】\n{local_context}"
        else:
            combined_context = f"【网络搜索信息】\n{web_context}"

        prompt = self.prompt_template.format(
            context=combined_context,
            question=question
        )

        answer = self.llm.get_response_content(prompt)

        return {
            "answer": answer,
            "sources": [result['url'] for result in search_results]
        }

    def query(self, question, use_web_search=False):
        if not self.has_vector_store:
            return self.query_standalone(question)

        if use_web_search and Config.ENABLE_WEB_SEARCH:
            return self.query_with_web_search(question)

        if not self.qa_chain:
            self.create_qa_chain()

        result = self.qa_chain({"query": question})
        return {
            "answer": result["result"],
            "sources": [doc.metadata.get("source", "Unknown") for doc in result.get("source_documents", [])]
        }

    def query_standalone(self, question):
        search_results = self.web_search.search(question)

        if search_results:
            web_context = "【相关学术资料】\n"
            for i, r in enumerate(search_results[:5], 1):
                web_context += f"{i}. {r.get('title', '')}\n"
                web_context += f"   来源: {r.get('source', '未知')}\n"
                web_context += f"   链接: {r.get('url', '')}\n"
                if r.get('description'):
                    web_context += f"   摘要: {r.get('description')[:200]}...\n"
                web_context += "\n"
        else:
            web_context = "【暂无网络搜索结果，将基于大模型知识进行回答】\n"

        prompt = self.prompt_template.format(
            context=web_context,
            question=question
        )

        answer = self.llm.get_response_content(prompt)

        sources = [r.get('url', '') for r in search_results] if search_results else []

        return {
            "answer": answer,
            "sources": sources
        }

    def search_and_download_literature(self, query, source='arxiv', download_count=3):
        return self.literature_downloader.download_literature(query, source, download_count)

    def academic_search_with_llm(self, question):
        steps_output = []

        step1_prompt = f"""【Step1 需求二次校验与学术语义锁定】
用户原始问题：{question}

请执行以下分析：
1. 拆解用户需求，输出3项核心信息：
   - 核心研究领域（如：人工智能-深度学习-计算机视觉）
   - 核心科学问题
   - 检索硬性约束（时间范围、文献等级、语种等）
2. 明确标注学术术语的专属定义

请用大模型分析并输出Step1的结果："""

        with st.spinner("Step1 需求解析与学术语义锁定..."):
            step1_result = self.llm.get_response_content(step1_prompt)
            steps_output.append(("Step1 需求解析", step1_result))

        step2_prompt = f"""【Step2 中文核心关键词体系构建】
基于Step1的分析结果，构建5类关键词结构化体系：
| 类型 | 定义 | 示例 |
|------|------|------|
| 核心必选词 | 检索式中必须100%包含 | ? |
| 同义词/缩写 | 领域通用全称/缩写 | ? |
| 上位领域词 | 一级/二级学科词 | ? |
| 下位细分词 | 细分研究方向 | ? |
| 排除禁用词 | 必须剔除的无关语义 | ? |

请用大模型分析并输出Step2的结果："""

        with st.spinner("Step2 关键词体系构建..."):
            step2_result = self.llm.get_response_content(step2_prompt)
            steps_output.append(("Step2 关键词构建", step2_result))

        return steps_output
