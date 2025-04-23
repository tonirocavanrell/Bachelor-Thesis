export enum OtherTag {
    EndpointsCompatible       = 'endpoints_compatible',
    AutotrainCompatible       = 'autotrain_compatible',
    EightBit                  = '8-bit',
    FourBit                   = '4-bit',
    Moe                       = 'moe',
    TextGenerationInference   = 'text-generation-inference',
    ModelIndex                = 'model-index',
    Merge                     = 'merge',
    CustomCode                = 'custom_code',
    TextEmbeddingsInference   = 'text-embeddings-inference',
    CO2EqEmissions            = 'co2_eq_emissions'
}

export enum PipelineTag {
    TextClassification           = 'text-classification',
    TokenClassification          = 'token-classification',
    TableQuestionAnswering       = 'table-question-answering',
    QuestionAnswering            = 'question-answering',
    ZeroShotClassification       = 'zero-shot-classification',
    Translation                  = 'translation',
    Summarization                = 'summarization',
    FeatureExtraction            = 'feature-extraction',
    TextGeneration               = 'text-generation',
    Text2TextGeneration          = 'text2text-generation',
    FillMask                     = 'fill-mask',
    SentenceSimilarity           = 'sentence-similarity',
    TextToSpeech                 = 'text-to-speech',
    TextToAudio                  = 'text-to-audio',
    ASR                          = 'automatic-speech-recognition',
    AudioToAudio                 = 'audio-to-audio',
    AudioClassification          = 'audio-classification',
    AudioTextToText              = 'audio-text-to-text',
    VoiceActivityDetection       = 'voice-activity-detection',
    DepthEstimation              = 'depth-estimation',
    ImageClassification          = 'image-classification',
    ObjectDetection              = 'object-detection',
    ImageSegmentation            = 'image-segmentation',
    TextToImage                  = 'text-to-image',
    ImageToText                  = 'image-to-text',
    ImageToImage                 = 'image-to-image',
    ImageToVideo                 = 'image-to-video',
    UnconditionalImageGeneration = 'unconditional-image-generation',
    VideoClassification          = 'video-classification',
    ReinforcementLearning        = 'reinforcement-learning',
    Robotics                     = 'robotics',
    TabularClassification        = 'tabular-classification',
    TabularRegression            = 'tabular-regression',
    TextRanking                  = 'text-ranking',
    TimeSeriesForecasting        = 'time-series-forecasting',
    TextToVideo                  = 'text-to-video',
    ImageTextToText              = 'image-text-to-text',
    VisualQuestionAnswering      = 'visual-question-answering',
    DocumentQuestionAnswering    = 'document-question-answering',
    ZeroShotImageClassification  = 'zero-shot-object-detection',
    GraphML                      = 'graph-ml',
    MaskGeneration               = 'mask-generation',
    TextTo3D                     = 'text-to-3d',
    ImageTo3D                    = 'image-to-3d',
    ImageFeatureExtraction       = 'image-feature-extraction',
    VideoTextToText              = 'video-text-to-text',
    KeypointDetection            = 'keypoint-detection',
    VisualDocumentRetrieval      = 'visual-document-retrieval',
    AnyToAny                     = 'any-to-any'
}

export enum SortField {
    RepositoryId = 'repository_id',
    CreatedAt    = 'created_at',
    Downloads    = 'downloads',
    Likes        = 'likes'
}

export enum SortOrder {
    Asc  = 'asc',
    Desc = 'desc'
}