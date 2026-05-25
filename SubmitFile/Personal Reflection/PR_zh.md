# 个人反思

## 我实际学到的内容

### 预处理比我预想的重要得多

老实说，在开始这个作业之前，我一直觉得 K-Means 挺简单的，就是先选一个 $K$，跑一下算法，再看看结果分成了什么类。但后来我很快发现，这种想法还是太乐观了。真正费时间的地方，其实是把数据整理到一个让聚类“有机会发挥作用”的状态。

最让我意外的是，如果我跳过标准化，结果会差很多。有些营养指标，比如维生素 A，数值能到 12000 IU，而蛋白质通常只到 50 g 左右。如果直接把这些数据丢给 K-Means，尺度大的特征会在欧式距离里完全压过其他特征，尺度小的特征基本就看不见了。我在敏感性分析里专门验证了这一点，差别非常明显，绝不是一点点影响。

PCA 也比我原本想象的重要得多。最开始我以为它主要只是压缩维度、让运算更快一点。但当我在全部 243 个有效特征上、不做 PCA 直接跑 K-Means 时，轮廓系数从 0.2521 降到了 0.1404。这个下降幅度很大，也让我对“维度灾难”有了非常具体的感觉，而不再只是课堂里听过的一句提醒。在 243 维空间里，欧式距离确实会变得没那么有信息量，PCA 才是让几何结构重新变得可用的关键。

缺失值这一块，我一开始试过简单的均值填补，但后来改成了距离加权的 KNN 插补，因为它更能保留局部的营养结构。这个改法谈不上多优雅，但实际效果更好。最后我花在调试预处理上的时间，比任何其他部分都多，这一点是我在开始前完全没想到的。

> **英文优化版**
> I went into this assignment thinking K-Means would be pretty straightforward: pick $K$, run it, and read the clusters. That confidence disappeared quickly. Most of my time was spent getting the data into a condition where clustering could actually produce something meaningful.
> Standardization turned out to be non-negotiable. Vitamin A can be around 12,000 IU, while protein is often near 50 g, so without scaling, a few large-magnitude variables dominated Euclidean distance. I checked this in the sensitivity analysis, and the performance drop was obvious.
> I also underestimated PCA. Running K-Means on all 243 valid features without PCA dropped the silhouette score from 0.2521 to 0.1404. That single result made the curse of dimensionality feel real rather than theoretical.
> For missing values, I started with mean imputation and then moved to distance-weighted KNN imputation to preserve local nutrition patterns. It is not the cleanest method, but it worked better for this dataset. In practice, preprocessing took more time than any other part of the project.

### GMM 和 K-Means：课堂内容在实践里到底是什么意思

第三周老师讲过，K-Means 本质上可以看成高斯混合模型（GMM）的一种特殊情况。更具体地说，就是把协方差信息丢掉，只保留每个簇的均值，再用硬分配代替软概率分配。我在课堂上是理解了这个概念，但直到我把两种方法都跑在同一份数据上并直接比较，才真正有感觉。

一开始我其实更看好 GMM。毕竟它是更一般的模型，而且能拟合椭圆形簇。数据里营养特征之间又有不少相关性，所以我原本觉得，和球状的 K-Means 相比，GMM 应该更合适。不过实际结果并没有明显体现出这种优势。BIC 选出来的 GMM（12 个 full-covariance 组件）轮廓系数还是低于 K-Means：0.2345 对 0.2521。

我觉得原因之一是，PCA 之后各个主成分已经彼此正交了，所以 full-covariance GMM 原本的优势被削弱了。老师在课上提到，K-Means 用的是欧式距离，而 GMM 内部更接近马氏距离；但如果 PCA 已经把特征去相关了，那么欧式距离其实就已经是马氏距离的一个合理近似了。这样一来，K-Means 反而因为 PCA 获得了一点“额外好处”。

老师还提到过，$K$ 本身其实也是一个潜变量，也就是说我们并不知道真正正确的簇数。对 K-Means，我是用 silhouette 来选 $K$；对 GMM，我是用 BIC 来选模型。我觉得这两条路线最后给出的结论差不多，这点很有帮助：它们都说明数据确实有一定结构，但结构并不算特别强。

> **英文优化版**
> In Week 3, we learned that K-Means can be treated as a restricted case of GMM: no covariance modeling, and hard assignment instead of soft probabilities. I understood the definition in class, but it only clicked after I ran both methods on the same data.
> I originally expected GMM to win, since it is more flexible and can model elliptical clusters. But the BIC-selected model (12 full-covariance components) still scored lower than K-Means on silhouette: 0.2345 vs 0.2521.
> My interpretation is that PCA reduced feature correlation, so the extra flexibility of full covariance mattered less. Once components are close to orthogonal, Euclidean distance is a more acceptable approximation, which may help K-Means.
> I selected $K$ for K-Means with silhouette and selected GMM size with BIC. Both paths pointed to a similar conclusion: there is real structure in the data, but it is not very sharp.

### 要小心那些看起来太漂亮的数字

有一个结果我一开始真的被“骗”到了：RobustScaler 的轮廓系数高达 0.7098。第一反应当然是很兴奋，甚至差点直接换成这个 scaler。但仔细看之后我发现，这个高分其实来自几何结构被扭曲了，导致一些被离群点主导的结构看起来异常清晰。也就是说，簇并没有真的更符合现实意义，只是内部指标变好看了。

这件事对我是个很重要的提醒。像 silhouette 这样的内部聚类指标，只能说明结果在几何上“长什么样”，并不能说明这个结果到底有没有现实意义。如果预处理把数据推到了一个奇怪的形状里，高 silhouette 也可能只是“看起来很好”。现在我对这种漂亮数字会谨慎很多，至少要先弄清楚它是怎么来的。

> **英文优化版**
> One result almost fooled me: with RobustScaler, the silhouette score jumped to 0.7098. I was excited at first and nearly switched to it right away.
> After digging deeper, I realized the score was inflated by geometric distortion, especially around outlier-driven patterns. So the metric looked great, but the clusters were not necessarily more meaningful.
> This taught me to treat internal metrics carefully. A high silhouette score can reflect a reshaped geometry, not better real-world interpretability.

### PCA 组件数到底多少才合适

关于 $n\_components$ 的敏感性分析，可以说是我做得最直接、最有用的一组实验。我测试了 5 到 50 个组件，结果发现，保留更少的组件时，silhouette 反而更好：5 个组件时是 0.3639，20 个组件时是 0.2521，到 50 个组件时已经降到 0.1806。

所以，“保留更多方差”和“聚类效果更好”这两件事确实不是一回事，具体的平衡点要看数据。我最后选了 20 个组件（保留 67.41% 方差），因为它是一个比较折中的选择：不是任何单项指标下最好的，但整体上还算稳定，也比较能解释。这让我对 bias-variance trade-off 的理解比以前更具体了，不再只是一个理论概念。

> **英文优化版**
> The $n\_components$ sensitivity test was one of the most useful experiments I ran. I tried values from 5 to 50, and fewer components actually gave better silhouette scores: 0.3639 at 5, 0.2521 at 20, and 0.1806 at 50.
> So keeping more variance does not automatically mean better clustering. I picked 20 components (67.41% explained variance) as a middle ground. It was not the top score on one metric, but it was stable and easier to interpret.

## 比我预想更难的地方

### 没有明显拐点的 K 值选择

Elbow 曲线真的很平，几乎看不出明显的拐角。很多教材里的例子都有一个很清楚的 elbow，但我的真实数据并不配合。我盯着它看了比应该有的时间更久，试图硬找出一个其实并不存在的弯折。

最后我还是改成把 silhouette 作为主要标准，把 elbow 当成辅助证据。这样做效果不错，K=7 成了 silhouette 的最优值，K=6 也很接近。现在回头看，这样处理其实更自然，只是当时我花了一些时间才愿意放弃“硬读” elbow。

> **英文优化版**
> Choosing $K$ was harder than I expected because the elbow curve was almost flat. Textbook plots often show a clean turning point, but mine did not.
> I spent too long trying to spot a bend that probably was not there. Eventually, I used silhouette as the main criterion and treated elbow as supporting evidence. That led to $K=7$ (with $K=6$ close behind), which felt like a much more defensible choice.

### 处理大量缺失值

有些营养列的缺失比例大约在 30% 到 70% 之间。最开始我试过把所有有缺失值的行都删掉，结果样本量直接从 2000 多掉到几百个。后来我改成只删除缺失比例超过 50% 的行，再对剩下的数据做距离加权 KNN 插补，最后保留了 497 个食品样本。我觉得这个折中方案明显更合理。

不过我也意识到，插补值本身仍然可能有问题。即便使用 KNN 插补，本质上你还是在用邻近食品的信息去“猜”缺失的营养值，而不是直接观察到它。对于某些特殊食品或者稀有微量营养素，这些估计可能还是不太准。我把这点写进了局限性里，但相比把缺失值全都简单塞成全局均值，这种做法还是更有说服力一些。

> **英文优化版**
> Missing data was a major headache. Some nutrition variables had missing rates between 30% and 70%.
> My first attempt was to drop every row with a missing value, but that cut the sample size from over 2,000 to only a few hundred. I then switched to a compromise: remove rows only when missingness was above 50%, and run distance-weighted KNN imputation on the rest. This kept 497 food samples, which was much more workable.
> I still treated the imputed values cautiously. Even with KNN, we are inferring nutrients from similar foods, not observing them directly. For unusual foods or rare micronutrients, errors are still possible. I included that limitation, but this approach was still more defensible than plain global-mean imputation.
