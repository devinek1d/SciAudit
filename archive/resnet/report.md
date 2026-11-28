# SciAudit Report

## Claim selection

I identified six claims in *Deep Residual Learning for Image Recognition* by Kaiming He, Xiangyu Zhang, Shaoqing Ren, and Jian Sun. I used the arXiv preprint, version 1, and recorded the PDF page where the authors state each claim. The wording below paraphrases the selected passages. [Source paper](https://arxiv.org/pdf/1512.03385v1)

| ID | Claim | Type | Source location |
| --- | --- | --- | --- |
| resnet_01 | On CIFAR-10, the 56-layer plain network has higher training and test error than the 20-layer plain network. | Experimental comparison | Page 1, Section 1, Figure 1 caption |
| resnet_02 | If the added layers can implement identity mappings, a deeper model should be able to attain a training error no higher than its shallower counterpart. | Conditional theoretical claim | Page 3, Section 3.1, Residual Learning |
| resnet_03 | On ImageNet, the 34-layer plain network has a higher validation error than the 18-layer plain network. | Experimental comparison | Page 4, Section 4.1, ImageNet Classification, paragraph discussing Table 2 |
| resnet_04 | On ImageNet, the 34-layer ResNet achieves a lower validation error under each of the three shortcut options (A, B, and C) than the 34-layer plain network. | Ablation comparison | Page 6, Section 4.1, Identity vs. Projection Shortcuts, paragraph discussing Table 3 |
| resnet_05 | ResNet-152 uses 11.3 billion FLOPs, fewer than VGG-16 at 15.3 billion and VGG-19 at 19.6 billion. | Computational efficiency | Page 7, Section 4.1, 101-layer and 152-layer ResNets |
| resnet_06 | In the CIFAR-10 ResNet series shown in the middle panel of Figure 6, classification accuracy improves as depth increases. | Experimental comparison | Page 7, Section 4.2, CIFAR-10 and Analysis, paragraph discussing the middle panel of Figure 6 |

The six claims are recorded in [inputs.jsonl](inputs.jsonl), each linked to the full structured article.
