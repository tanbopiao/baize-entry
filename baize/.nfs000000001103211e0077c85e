"""白泽 baize-entry —— 可查证的知识入口。

输入一个问题，得到带证据链的答案：每个结论标注原始来源和
适用条件，同一问题的不同观点并排呈现，分歧点一目了然。

纯标准库实现；检索能力通过适配器注入，引擎不持有任何凭据。
"""
from .models import Answer, Evidence, Viewpoint
from .pipeline import BaizeEngine

__version__ = "0.1.0"

__all__ = ["Answer", "Evidence", "Viewpoint", "BaizeEngine", "__version__"]
