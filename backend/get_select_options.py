import pandas as pd
from io import StringIO

csv_data = """
id  |                        value                         | category_name |                        label
------+------------------------------------------------------+---------------+------------------------------------------------------
 5223 | sahil2801/CodeAlpaca-20k                             | dataset       | sahil2801/CodeAlpaca-20k
 5881 | Trelis/function_calling_v3                           | dataset       | Trelis/function_calling_v3
 5175 | bigcode/self-oss-instruct-sc2-exec-filter-50k        | dataset       | bigcode/self-oss-instruct-sc2-exec-filter-50k
 5936 | ruslanmv/ai-medical-dataset                          | dataset       | ruslanmv/ai-medical-dataset
 5091 | open-web-math/open-web-math                          | dataset       | open-web-math/open-web-math
 5359 | Replete-AI/code_bagel_hermes-2.5                     | dataset       | Replete-AI/code_bagel_hermes-2.5
 5797 | HuggingFaceTB/cosmopedia-100k                        | dataset       | HuggingFaceTB/cosmopedia-100k
 5783 | m-a-p/COIG-CQIA                                      | dataset       | m-a-p/COIG-CQIA
 5026 | Locutusque/function-calling-chatml                   | dataset       | Locutusque/function-calling-chatml
 5623 | KBlueLeaf/danbooru2023-webp-4Mpixel                  | dataset       | KBlueLeaf/danbooru2023-webp-4Mpixel
 6439 | bigcode/the-stack-smol-xl                            | dataset       | bigcode/the-stack-smol-xl
 5661 | BeIR/hotpotqa                                        | dataset       | BeIR/hotpotqa
 6255 | Cohere/wikipedia-2023-11-embed-multilingual-v3       | dataset       | Cohere/wikipedia-2023-11-embed-multilingual-v3
 6406 | shailja/Verilog_GitHub                               | dataset       | shailja/Verilog_GitHub
 5264 | nickrosh/Evol-Instruct-Code-80k-v1                   | dataset       | nickrosh/Evol-Instruct-Code-80k-v1
 5310 | argilla/ultrafeedback-binarized-preferences          | dataset       | argilla/ultrafeedback-binarized-preferences
 5684 | sentence-transformers/quora-duplicates               | dataset       | sentence-transformers/quora-duplicates
 5669 | openbmb/UltraInteract_sft                            | dataset       | openbmb/UltraInteract_sft
 6243 | jtatman/hypnosis_dataset                             | dataset       | jtatman/hypnosis_dataset
 6269 | PatronusAI/financebench                              | dataset       | PatronusAI/financebench
 5557 | MaziyarPanahi/WizardLM_evol_instruct_V2_196k         | dataset       | MaziyarPanahi/WizardLM_evol_instruct_V2_196k
 5803 | abacusai/HellaSwag_DPO_FewShot                       | dataset       | abacusai/HellaSwag_DPO_FewShot
 5358 | Vezora/Tested-143k-Python-Alpaca                     | dataset       | Vezora/Tested-143k-Python-Alpaca
 6429 | erfanzar/UltraChat-Mixin                             | dataset       | erfanzar/UltraChat-Mixin
 5341 | BAAI/TACO                                            | dataset       | BAAI/TACO
 6461 | HausaNLP/AfriSenti-Twitter                           | dataset       | HausaNLP/AfriSenti-Twitter
 5275 | argilla/magpie-ultra-v0.1                            | dataset       | argilla/magpie-ultra-v0.1
 6230 | bible-nlp/biblenlp-corpus                            | dataset       | bible-nlp/biblenlp-corpus
 5089 | embedding-data/altlex                                | dataset       | embedding-data/altlex
 5992 | JetBrains/KStack-clean                               | dataset       | JetBrains/KStack-clean
 6251 | Anthropic/persuasion                                 | dataset       | Anthropic/persuasion
 5029 | yahma/alpaca-cleaned                                 | dataset       | yahma/alpaca-cleaned
 5076 | flax-sentence-embeddings/stackexchange_xml           | dataset       | flax-sentence-embeddings/stackexchange_xml
 5075 | mlabonne/FineTome-100k                               | dataset       | mlabonne/FineTome-100k
 5221 | ajibawa-2023/Code-290k-ShareGPT                      | dataset       | ajibawa-2023/Code-290k-ShareGPT
 5344 | THUDM/AgentInstruct                                  | dataset       | THUDM/AgentInstruct
 5754 | Muennighoff/P3                                       | dataset       | Muennighoff/P3
 5853 | virattt/financial-qa-10K                             | dataset       | virattt/financial-qa-10K
 6254 | Locutusque/hyperion-v3.0                             | dataset       | Locutusque/hyperion-v3.0
 5240 | bigcode/the-stack                                    | dataset       | bigcode/the-stack
 5030 | Vezora/Tested-22k-Python-Alpaca                      | dataset       | Vezora/Tested-22k-Python-Alpaca
 6361 | Helsinki-NLP/bible_para                              | dataset       | Helsinki-NLP/bible_para
 4969 | m-a-p/CodeFeedback-Filtered-Instruction              | dataset       | m-a-p/CodeFeedback-Filtered-Instruction
 5009 | uonlp/CulturaX                                       | dataset       | uonlp/CulturaX
 5365 | mlfoundations/dclm-baseline-1.0-parquet              | dataset       | mlfoundations/dclm-baseline-1.0-parquet
 4982 | Intel/orca_dpo_pairs                                 | dataset       | Intel/orca_dpo_pairs
 6164 | ajibawa-2023/SlimOrca-ShareGPT                       | dataset       | ajibawa-2023/SlimOrca-ShareGPT
 5115 | argilla/distilabel-capybara-dpo-7k-binarized         | dataset       | argilla/distilabel-capybara-dpo-7k-binarized
 5523 | argilla/OpenHermesPreferences                        | dataset       | argilla/OpenHermesPreferences
 5919 | bigscience/xP3mt                                     | dataset       | bigscience/xP3mt
 5080 | embedding-data/sentence-compression                  | dataset       | embedding-data/sentence-compression
 5043 | mlabonne/orpo-dpo-mix-40k                            | dataset       | mlabonne/orpo-dpo-mix-40k
 5252 | SkunkworksAI/reasoning-0.01                          | dataset       | SkunkworksAI/reasoning-0.01
 5247 | codeparrot/github-code-clean                         | dataset       | codeparrot/github-code-clean
 5105 | jondurbin/airoboros-2.2                              | dataset       | jondurbin/airoboros-2.2
 5795 | HuggingFaceH4/orca_dpo_pairs                         | dataset       | HuggingFaceH4/orca_dpo_pairs
 5084 | anon8231489123/ShareGPT_Vicuna_unfiltered            | dataset       | anon8231489123/ShareGPT_Vicuna_unfiltered
 5856 | KBlueLeaf/danbooru2023-metadata-database             | dataset       | KBlueLeaf/danbooru2023-metadata-database
 5003 | lmsys/lmsys-chat-1m                                  | dataset       | lmsys/lmsys-chat-1m
 6462 | aixsatoshi/Chat-with-cosmopedia                      | dataset       | aixsatoshi/Chat-with-cosmopedia
 4985 | garage-bAInd/Open-Platypus                           | dataset       | garage-bAInd/Open-Platypus
 5078 | HuggingFaceTB/cosmopedia                             | dataset       | HuggingFaceTB/cosmopedia
 6270 | rickRossie/bluemoon_roleplay_chat_data_300k_messages | dataset       | rickRossie/bluemoon_roleplay_chat_data_300k_messages
 5555 | glaiveai/glaive-code-assistant-v2                    | dataset       | glaiveai/glaive-code-assistant-v2
 5659 | theblackcat102/evol-codealpaca-v1                    | dataset       | theblackcat102/evol-codealpaca-v1
 6359 | ShenRuililin/MedicalQnA                              | dataset       | ShenRuililin/MedicalQnA
 6142 | sentence-transformers/embedding-training-data        | dataset       | sentence-transformers/embedding-training-data
 5573 | HiTZ/euscrawl                                        | dataset       | HiTZ/euscrawl
 6334 | Locutusque/hercules-v2.0                             | dataset       | Locutusque/hercules-v2.0
 4964 | teknium/OpenHermes-2.5                               | dataset       | teknium/OpenHermes-2.5
 6195 | MBZUAI-Paris/Darija-SFT-Mixture                      | dataset       | MBZUAI-Paris/Darija-SFT-Mixture
 5592 | keivalya/MedQuad-MedicalQnADataset                   | dataset       | keivalya/MedQuad-MedicalQnADataset
 5141 | gretelai/synthetic_text_to_sql                       | dataset       | gretelai/synthetic_text_to_sql
 5668 | xz56/react-llama                                     | dataset       | xz56/react-llama
 6175 | espnet/yodas                                         | dataset       | espnet/yodas
 5289 | math-ai/StackMathQA                                  | dataset       | math-ai/StackMathQA
 4965 | fka/awesome-chatgpt-prompts                          | dataset       | fka/awesome-chatgpt-prompts
 6148 | codeparrot/github-code                               | dataset       | codeparrot/github-code
 5640 | ajibawa-2023/Python-Code-23k-ShareGPT                | dataset       | ajibawa-2023/Python-Code-23k-ShareGPT
 5328 | athirdpath/DPO_Pairs-Roleplay-Alpaca-NSFW            | dataset       | athirdpath/DPO_Pairs-Roleplay-Alpaca-NSFW
 5454 | chargoddard/commitpack-ft-instruct-rated             | dataset       | chargoddard/commitpack-ft-instruct-rated
 5212 | stingning/ultrachat                                  | dataset       | stingning/ultrachat
 5935 | omi-health/medical-dialogue-to-soap-summary          | dataset       | omi-health/medical-dialogue-to-soap-summary
 5095 | sentence-transformers/all-nli                        | dataset       | sentence-transformers/all-nli
 5804 | JetBrains/KExercises                                 | dataset       | JetBrains/KExercises
 5284 | mlabonne/guanaco-llama2-1k                           | dataset       | mlabonne/guanaco-llama2-1k
 4981 | Open-Orca/SlimOrca                                   | dataset       | Open-Orca/SlimOrca
 5939 | Salesforce/wikitext                                  | dataset       | Salesforce/wikitext
 4997 | tiiuae/falcon-refinedweb                             | dataset       | tiiuae/falcon-refinedweb
 4976 | bigcode/starcoderdata                                | dataset       | bigcode/starcoderdata
 5415 | CollectiveCognition/chats-data-2023-09-22            | dataset       | CollectiveCognition/chats-data-2023-09-22
 5079 | embedding-data/PAQ_pairs                             | dataset       | embedding-data/PAQ_pairs
 4987 | meta-math/MetaMathQA                                 | dataset       | meta-math/MetaMathQA
 4996 | OpenAssistant/oasst1                                 | dataset       | OpenAssistant/oasst1
 4998 | m-a-p/Code-Feedback                                  | dataset       | m-a-p/Code-Feedback
 5900 | arcee-ai/agent-data                                  | dataset       | arcee-ai/agent-data
 5018 | ise-uiuc/Magicoder-Evol-Instruct-110K                | dataset       | ise-uiuc/Magicoder-Evol-Instruct-110K
 5775 | takala/financial_phrasebank                          | dataset       | takala/financial_phrasebank
 4974 | allenai/c4                                           | dataset       | allenai/c4
 5642 | TIGER-Lab/WebInstructSub                             | dataset       | TIGER-Lab/WebInstructSub
 5086 | glaiveai/glaive-code-assistant-v3                    | dataset       | glaiveai/glaive-code-assistant-v3
 6478 | Locutusque/hercules-v6.1                             | dataset       | Locutusque/hercules-v6.1
 5005 | togethercomputer/RedPajama-Data-1T                   | dataset       | togethercomputer/RedPajama-Data-1T
 5710 | SenseLLM/ReflectionSeq-GPT                           | dataset       | SenseLLM/ReflectionSeq-GPT
 5726 | HuggingFaceH4/CodeAlpaca_20K                         | dataset       | HuggingFaceH4/CodeAlpaca_20K
 5405 | Rogendo/English-Swahili-Sentence-Pairs               | dataset       | Rogendo/English-Swahili-Sentence-Pairs
 6036 | pixparse/idl-wds                                     | dataset       | pixparse/idl-wds
 5423 | jtatman/python-code-dataset-500k                     | dataset       | jtatman/python-code-dataset-500k
 4978 | cerebras/SlimPajama-627B                             | dataset       | cerebras/SlimPajama-627B
 5145 | bigcode/the-stack-dedup                              | dataset       | bigcode/the-stack-dedup
 4966 | microsoft/orca-math-word-problems-200k               | dataset       | microsoft/orca-math-word-problems-200k
 6460 | DatadudeDev/Bible                                    | dataset       | DatadudeDev/Bible
 6264 | Shekswess/medical_llama3_instruct_dataset_short      | dataset       | Shekswess/medical_llama3_instruct_dataset_short
 5593 | allenai/WildChat-1M                                  | dataset       | allenai/WildChat-1M
 5796 | CausalLM/Refined-Anime-Text                          | dataset       | CausalLM/Refined-Anime-Text
 5036 | codeparrot/apps                                      | dataset       | codeparrot/apps
 5455 | coseal/CodeUltraFeedback_binarized                   | dataset       | coseal/CodeUltraFeedback_binarized
 5355 | bigscience/xP3                                       | dataset       | bigscience/xP3
 5891 | RUCKBReasoning/TableLLM-SFT                          | dataset       | RUCKBReasoning/TableLLM-SFT
 5040 | HuggingFaceFW/fineweb-edu                            | dataset       | HuggingFaceFW/fineweb-edu
 5450 | wenbopan/Fusang-v1                                   | dataset       | wenbopan/Fusang-v1
 5802 | abacusai/ARC_DPO_FewShot                             | dataset       | abacusai/ARC_DPO_FewShot
 5414 | EleutherAI/proof-pile-2                              | dataset       | EleutherAI/proof-pile-2
 5274 | Replete-AI/code_bagel                                | dataset       | Replete-AI/code_bagel
 5155 | bugdaryan/sql-create-context-instruction             | dataset       | bugdaryan/sql-create-context-instruction
 5728 | TokenBender/code_instructions_122k_alpaca_style      | dataset       | TokenBender/code_instructions_122k_alpaca_style
 5336 | HiTZ/latxa-corpus-v1.1                               | dataset       | HiTZ/latxa-corpus-v1.1
 5711 | SenseLLM/ReflectionSeq-DS                            | dataset       | SenseLLM/ReflectionSeq-DS
 5451 | wenbopan/OpenOrca-zh-20k                             | dataset       | wenbopan/OpenOrca-zh-20k
 5081 | embedding-data/WikiAnswers                           | dataset       | embedding-data/WikiAnswers
 5032 | nvidia/HelpSteer                                     | dataset       | nvidia/HelpSteer
 5536 | Locutusque/Hercules-v3.0                             | dataset       | Locutusque/Hercules-v3.0
 5591 | nampdn-ai/tiny-codes                                 | dataset       | nampdn-ai/tiny-codes
 5279 | deepmind/code_contests                               | dataset       | deepmind/code_contests
 5851 | abacusai/MetaMath_DPO_FewShot                        | dataset       | abacusai/MetaMath_DPO_FewShot
 4994 | databricks/databricks-dolly-15k                      | dataset       | databricks/databricks-dolly-15k
 5616 | IlyaGusev/gpt_roleplay_realm                         | dataset       | IlyaGusev/gpt_roleplay_realm
 5337 | CyberNative/Code_Vulnerability_Security_DPO          | dataset       | CyberNative/Code_Vulnerability_Security_DPO
 5229 | IlyaGusev/saiga_scored                               | dataset       | IlyaGusev/saiga_scored
 5090 | embedding-data/simple-wiki                           | dataset       | embedding-data/simple-wiki
 6342 | PleIAs/YouTube-Commons                               | dataset       | PleIAs/YouTube-Commons
 5008 | teknium/openhermes                                   | dataset       | teknium/openhermes
 5416 | MaziyarPanahi/truthy-dpo-v0.1-axolotl                | dataset       | MaziyarPanahi/truthy-dpo-v0.1-axolotl
 6358 | occiglot/occiglot-fineweb-v0.5                       | dataset       | occiglot/occiglot-fineweb-v0.5
 6330 | ajibawa-2023/Code-74k-ShareGPT                       | dataset       | ajibawa-2023/Code-74k-ShareGPT
 5524 | Locutusque/hyperion-v2.0                             | dataset       | Locutusque/hyperion-v2.0
 5452 | openbmb/RLAIF-V-Dataset                              | dataset       | openbmb/RLAIF-V-Dataset
 5127 | WhiteRabbitNeo/WRN-Chapter-1                         | dataset       | WhiteRabbitNeo/WRN-Chapter-1
 5670 | Locutusque/hercules-v4.0                             | dataset       | Locutusque/hercules-v4.0
 5594 | flytech/python-codes-25k                             | dataset       | flytech/python-codes-25k
 4963 | HuggingFaceH4/ultrafeedback_binarized                | dataset       | HuggingFaceH4/ultrafeedback_binarized
 5348 | sentence-transformers/stsb                           | dataset       | sentence-transformers/stsb
 5024 | wikimedia/wikipedia                                  | dataset       | wikimedia/wikipedia
 5643 | Locutusque/hercules-v5.0                             | dataset       | Locutusque/hercules-v5.0
 4972 | Open-Orca/OpenOrca                                   | dataset       | Open-Orca/OpenOrca
 6318 | zetavg/ShareGPT-Processed                            | dataset       | zetavg/ShareGPT-Processed
 5021 | HuggingFaceFW/fineweb                                | dataset       | HuggingFaceFW/fineweb
 5556 | mlabonne/chatml-OpenHermes2.5-dpo-binarized-alpha    | dataset       | mlabonne/chatml-OpenHermes2.5-dpo-binarized-alpha
 5232 | iamtarun/python_code_instructions_18k_alpaca         | dataset       | iamtarun/python_code_instructions_18k_alpaca
 5363 | bigcode/the-stack-v2                                 | dataset       | bigcode/the-stack-v2
 4973 | cognitivecomputations/dolphin-coder                  | dataset       | cognitivecomputations/dolphin-coder
 5618 | bigcode/guanaco-commits                              | dataset       | bigcode/guanaco-commits
 5121 | bigcode/commitpackft                                 | dataset       | bigcode/commitpackft
 6246 | Hypersniper/philosophy_dialogue                      | dataset       | Hypersniper/philosophy_dialogue
 5660 | heliosbrahma/mental_health_chatbot_dataset           | dataset       | heliosbrahma/mental_health_chatbot_dataset
 5242 | teknium/GPT4-LLM-Cleaned                             | dataset       | teknium/GPT4-LLM-Cleaned
 5038 | glaiveai/glaive-function-calling-v2                  | dataset       | glaiveai/glaive-function-calling-v2
 5100 | embedding-data/SPECTER                               | dataset       | embedding-data/SPECTER
 5321 | sentence-transformers/natural-questions              | dataset       | sentence-transformers/natural-questions
 5477 | mwitiderrick/SwahiliPlatypus                         | dataset       | mwitiderrick/SwahiliPlatypus
 4986 | TIGER-Lab/MathInstruct                               | dataset       | TIGER-Lab/MathInstruct
 5987 | pixparse/pdfa-eng-wds                                | dataset       | pixparse/pdfa-eng-wds
 6019 | mlabonne/Evol-Instruct-Python-26k                    | dataset       | mlabonne/Evol-Instruct-Python-26k
 5453 | layoric/tiny-codes-alpaca                            | dataset       | layoric/tiny-codes-alpaca
 5478 | THUDM/LongWriter-6k                                  | dataset       | THUDM/LongWriter-6k
 5177 | HuggingFaceM4/the_cauldron                           | dataset       | HuggingFaceM4/the_cauldron
 5852 | HaltiaAI/Her-The-Movie-Samantha-and-Theodore-Dataset | dataset       | HaltiaAI/Her-The-Movie-Samantha-and-Theodore-Dataset
 5050 | ise-uiuc/Magicoder-OSS-Instruct-75K                  | dataset       | ise-uiuc/Magicoder-OSS-Instruct-75K
 5023 | NousResearch/hermes-function-calling-v1              | dataset       | NousResearch/hermes-function-calling-v1
"""

# Replace pipe separators and extra spaces
df = pd.read_csv(StringIO(csv_data), sep=r'\s*\|\s*', engine='python')

# Build the TypeScript array
entries = ",\n".join(
    f"  {{ value: '{row['value']}', label: '{row['label']}' }}"
    for _, row in df.iterrows()
)
ts_array = (
    "export const languageOptions: SelectOption[] = [\n"
    + entries +
    "\n];"
)

print(ts_array)