# 个人反思

## 我实际学到的内容

### 预处理比我预想的重要得多

老实说，在开始这个作业之前，我一直觉得 K-Means 挺简单的，就是先选一个 $K$，跑一下算法，再看看结果分成了什么类。但后来我很快发现，这种想法还是太乐观了。真正费时间的地方，其实是把数据整理到一个让聚类“有机会发挥作用”的状态。

最让我意外的是，如果我跳过标准化，结果会差很多。有些营养指标，比如维生素 A，数值能到 12000 IU，而蛋白质通常只到 50 g 左右。如果直接把这些数据丢给 K-Means，尺度大的特征会在欧式距离里完全压过其他特征，尺度小的特征基本就看不见了。我在敏感性分析里专门验证了这一点，差别非常明显，绝不是一点点影响。

PCA 也比我原本想象的重要得多。最开始我以为它主要只是压缩维度、让运算更快一点。但当我在全部 243 个有效特征上、不做 PCA 直接跑 K-Means 时，轮廓系数从 0.2521 降到了 0.1404。这个下降幅度很大，也让我对“维度灾难”有了非常具体的感觉，而不再只是课堂里听过的一句提醒。在 243 维空间里，欧式距离确实会变得没那么有信息量，PCA 才是让几何结构重新变得可用的关键。

缺失值这一块，我一开始试过简单的均值填补，但后来改成了距离加权的 KNN 插补，因为它更能保留局部的营养结构。这个改法谈不上多优雅，但实际效果更好。最后我花在调试预处理上的时间，比任何其他部分都多，这一点是我在开始前完全没想到的。

> To be honest, before starting this assignment, I always thought K-Means was quite simple. I would just choose a value for $K$, run the algorithm, and then see what categories the results were divided into. But later, I quickly realized that this idea was still too optimistic. The actual time-consuming part was actually organizing the data in a way that allowed the clustering to "have a chance to work".
> What surprised me the most was that if I skipped the standardization process, the results would be much worse. For some nutritional indicators, such as vitamin A, the value could reach 12,000 IU, while the protein content usually only reached around 50 g. If these data were directly fed into K-Means, the features with large scales would completely overshadow the other features in the Euclidean distance, and the features with small scales would basically be invisible. I specifically verified this point in the sensitivity analysis, and the difference was extremely obvious, not just a slight effect.
> PCA turned out to be much more important than I originally thought. At first, I thought it was mainly just for reducing dimensions and making the computations faster. But when I ran K-Means directly on all 243 effective features without using PCA, the silhouette coefficient dropped from 0.2521 to 0.1404. This significant drop gave me a very concrete sense of the "dimension disaster" and made me no longer just hear it as a mere reminder from the classroom. In a 243-dimensional space, the Euclidean distance does indeed become less informative. PCA is the key that makes the geometric structure usable again.
> Regarding the missing values, I initially tried simple mean imputation, but later switched to distance-weighted KNN interpolation because it could better preserve the local structural information. This method is not particularly elegant, but it works much better in practice. The time I spent on debugging the preprocessing was more than that of any other part, and this was something I never anticipated before when I started.

> **英文修订补充（不替换原文）**
> To be honest, before starting this assignment, I thought K-Means was straightforward: choose a value of $K$, run the algorithm, and inspect the resulting clusters. I soon realized this view was overly optimistic. The most time-consuming part was preparing the data so that clustering had a fair chance to reveal meaningful structure.
> What surprised me most was how much performance deteriorated when standardization was skipped. Some nutritional variables, such as vitamin A, can reach 12,000 IU, while protein is typically around 50 g. If these features are fed directly into K-Means, large-scale variables dominate the Euclidean distance and small-scale variables become nearly irrelevant. I verified this explicitly in the sensitivity analysis; the impact was substantial rather than marginal.
> PCA also proved far more important than I had expected. Initially, I viewed PCA mainly as a dimensionality-reduction step for computational efficiency. However, when I ran K-Means on all 243 valid features without PCA, the silhouette score dropped from 0.2521 to 0.1404. This large decline gave me a concrete understanding of the curse of dimensionality. In a 243-dimensional space, Euclidean distances become less informative, and PCA was essential for recovering a usable geometric structure.
> For missing data, I first tried simple mean imputation, then switched to distance-weighted KNN imputation because it better preserved local nutritional structure. The approach is not particularly elegant, but it performed better in practice. In the end, I spent more time debugging preprocessing than on any other part of the project, which I had not anticipated at the beginning.

### 0.24 的轮廓系数其实不算差

刚拿到 0.2521 这个轮廓系数的时候，我第一反应是：是不是哪里做错了。网上很多例子都能看到 0.6 甚至更高的分数，所以我一度还想继续把它往上提。

但在对比了 K-Means、GMM、Agglomerative 和 DBSCAN 的结果，再结合散点图之后，我开始觉得这个较低的分数也许只是反映了数据本身。食品的营养画像不像那种“教科书式”的分离数据集，它更像是一种连续渐变的结构。比如“高蛋白食物”和“高碳水食物”之间并没有特别清晰的边界，更像是一个光谱。

这对我来说确实是个观念上的转变。我之前把 silhouette 想得有点像及格线，好像低于 0.5 就说明结果不对。但在看过图和数据之后，这种想法显得太简单了。如果真实结构本来就有重叠，那么 0.24 左右的分数也完全可能是合理的。

我一开始还对 DBSCAN 的分数理解错了一点。它显示 0.4222，看起来明显更高，但后来我才意识到这个分数只是在内点上算的，所以和别的方法其实不能直接比。这种比较上的“陷阱”还是很容易掉进去的。

> When I first got the contour coefficient of 0.2521, my first reaction was: Did I do something wrong? I could see many examples online with scores of 0.6 or even higher, so I even considered trying to raise it further.
> However, after comparing the results of K-Means, GMM, Agglomerative and DBSCAN, and combining them with the scatter plot, I began to think that this relatively low score might merely reflect the nature of the data itself. The nutritional profile of food is not like those "textbook-style" separated data sets; it is more like a continuous and gradual structure. For example, there is no particularly clear boundary between "high-protein foods" and "high-carbohydrate foods"; it is more like a spectrum.
> This was indeed a conceptual shift for me. Previously, I had regarded silhouette as somewhat like a passing grade, thinking that anything below 0.5 indicated an incorrect result. But after looking at the graphs and data, this notion seemed too simplistic. If the actual structure inherently has overlaps, then a score of around 0.24 could very well be reasonable.
> At first, I misunderstood the score of DBSCAN a little. It showed 0.4222, which seemed much higher. But later I realized that this score was calculated only for the core points, so it couldn't be directly compared with other methods. Such "traps" in comparison are quite easy to fall into.

> **英文修订补充（不替换原文）**
> When I first obtained a silhouette score of 0.2521, my immediate reaction was that I might have made a mistake. Many online examples report values around 0.6 or higher, so I initially considered trying to push the score further upward.
> However, after comparing K-Means, GMM, Agglomerative Clustering, and DBSCAN, and examining the scatter plots, I began to think this relatively low score may simply reflect the intrinsic structure of the data. Nutritional profiles are not like clean, textbook-style separable datasets; they are more continuous and gradient-like. For instance, there is no sharp boundary between high-protein and high-carbohydrate foods; the transition is more spectral.
> This was an important conceptual shift for me. I had previously treated the silhouette score as if it were a pass/fail threshold, assuming values below 0.5 indicated a poor result. After reviewing both visualizations and numerical outputs, I realized that this interpretation was too simplistic. If the true structure is inherently overlapping, a score around 0.24 can still be reasonable.
> I also initially misinterpreted DBSCAN's score. Its value of 0.4222 looked clearly higher, but I later realized this was computed only on non-noise points, so it is not directly comparable to scores from methods that label all points. This is an easy comparison trap to fall into.

### GMM 和 K-Means：课堂内容在实践里到底是什么意思

第三周老师讲过，K-Means 本质上可以看成高斯混合模型（GMM）的一种特殊情况。更具体地说，就是把协方差信息丢掉，只保留每个簇的均值，再用硬分配代替软概率分配。我在课堂上是理解了这个概念，但直到我把两种方法都跑在同一份数据上并直接比较，才真正有感觉。

一开始我其实更看好 GMM。毕竟它是更一般的模型，而且能拟合椭圆形簇。数据里营养特征之间又有不少相关性，所以我原本觉得，和球状的 K-Means 相比，GMM 应该更合适。不过实际结果并没有明显体现出这种优势。BIC 选出来的 GMM（12 个 full-covariance 组件）轮廓系数还是低于 K-Means：0.2345 对 0.2521。

我觉得原因之一是，PCA 之后各个主成分已经彼此正交了，所以 full-covariance GMM 原本的优势被削弱了。老师在课上提到，K-Means 用的是欧式距离，而 GMM 内部更接近马氏距离；但如果 PCA 已经把特征去相关了，那么欧式距离其实就已经是马氏距离的一个合理近似了。这样一来，K-Means 反而因为 PCA 获得了一点“额外好处”。

老师还提到过，$K$ 本身其实也是一个潜变量，也就是说我们并不知道真正正确的簇数。对 K-Means，我是用 silhouette 来选 $K$；对 GMM，我是用 BIC 来选模型。我觉得这两条路线最后给出的结论差不多，这点很有帮助：它们都说明数据确实有一定结构，但结构并不算特别强。

> In the third week, the teacher explained that K-Means can essentially be regarded as a special case of the Gaussian Mixture Model (GMM). More specifically, the covariance information is discarded, only the mean of each cluster is retained, and hard assignment is used instead of soft probability assignment. I understood this concept in class, but it wasn't until I ran both methods on the same dataset and directly compared them that I truly got the hang of it.
> At the beginning, I actually had a higher expectation for GMM. After all, it is a more general model and can fit elliptical clusters. There are also many correlations among the nutritional features in the data, so I originally thought that compared to the spherical K-Means, GMM should be more suitable. However, the actual results did not clearly demonstrate this advantage. The silhouette coefficient of the GMM selected by BIC (with 12 full-covariance components) was still lower than that of K-Means: 0.2345 versus 0.2521.
> One of the reasons I think is that after PCA, each principal component has become orthogonal to each other, so the original advantage of the full-covariance GMM has been weakened. The teacher mentioned in class that K-Means uses Euclidean distance, while GMM uses a more similar Mahalanobis distance within itself; but if PCA has already correlated the features, then the Euclidean distance is actually a reasonable approximation of the Mahalanobis distance. As a result, K-Means actually gains a little "extra benefit" because of PCA.
> The teacher also mentioned that $K$ itself is actually a latent variable, meaning that we don't know the truly correct number of clusters. For K-Means, I use silhouette to select $K$; for GMM, I use BIC to select the model. I think the conclusions given by these two approaches are quite similar, which is very helpful: they both indicate that the data does have some structure, but the structure is not particularly strong.

> **英文修订补充（不替换原文）**
> In Week 3, the lecturer explained that K-Means can be viewed as a special case of a Gaussian Mixture Model (GMM). More specifically, covariance structure is ignored, only cluster means are retained, and hard assignments replace soft probabilistic assignments. I understood this in theory, but the idea became much clearer only after running both methods on the same dataset and comparing them directly.
> Initially, I expected GMM to perform better. It is a more general model and can represent elliptical clusters. Because many nutritional variables are correlated, I assumed GMM would be more appropriate than the spherical-cluster assumption of K-Means. In practice, however, this advantage did not clearly appear. The BIC-selected GMM (12 full-covariance components) still produced a lower silhouette score than K-Means: 0.2345 versus 0.2521.
> One plausible reason is that PCA makes principal components orthogonal, which weakens the advantage of full-covariance GMM. As discussed in class, K-Means relies on Euclidean distance, whereas GMM is more closely related to Mahalanobis geometry through covariance modeling. Once PCA has decorrelated the features, Euclidean distance becomes a more reasonable approximation, and K-Means may gain an indirect benefit.
> The lecturer also noted that $K$ is itself a latent quantity, so the true number of clusters is unknown. I used silhouette analysis to select $K$ for K-Means and BIC for GMM model selection. The two approaches led to broadly consistent conclusions: the data contains meaningful structure, but that structure is not especially strong.

### 要小心那些看起来太漂亮的数字

有一个结果我一开始真的被“骗”到了：RobustScaler 的轮廓系数高达 0.7098。第一反应当然是很兴奋，甚至差点直接换成这个 scaler。但仔细看之后我发现，这个高分其实来自几何结构被扭曲了，导致一些被离群点主导的结构看起来异常清晰。也就是说，簇并没有真的更符合现实意义，只是内部指标变好看了。

这件事对我是个很重要的提醒。像 silhouette 这样的内部聚类指标，只能说明结果在几何上“长什么样”，并不能说明这个结果到底有没有现实意义。如果预处理把数据推到了一个奇怪的形状里，高 silhouette 也可能只是“看起来很好”。现在我对这种漂亮数字会谨慎很多，至少要先弄清楚它是怎么来的。

> There was one result that truly "tricked" me at the beginning: The silhouette coefficient of RobustScaler was as high as 0.7098. The first reaction was naturally very excited, and I almost immediately switched to this scaler. But upon closer inspection, I discovered that this high score actually resulted from the distortion of the geometric structure, causing some structures dominated by outliers to appear exceptionally clear. That is to say, the clusters did not truly conform to the real meaning; it was just that the internal indicators looked better.
> This incident serves as a very important reminder for me. Indicators like silhouette, which are internal clustering metrics, can only describe the "shape" of the result geometrically, but they cannot indicate whether this result has any practical significance. If the preprocessing transforms the data into a strange shape, a high silhouette score might merely mean that it "looks good" from a visual perspective. Now, I am much more cautious about such attractive numbers. At the very least, I need to figure out how they were derived.

> **英文修订补充（不替换原文）**
> One result initially misled me: the silhouette score with RobustScaler reached 0.7098. My first reaction was excitement, and I almost switched to that scaler immediately. After closer inspection, however, I found that the high score mainly came from geometric distortion, which made outlier-driven patterns appear artificially well separated. In other words, the clusters were not necessarily more meaningful in practice; the internal metric simply looked better.
> This was an important reminder. Internal clustering metrics such as silhouette describe geometric compactness and separation, but they do not by themselves guarantee practical interpretability. If preprocessing reshapes the data into an artificial geometry, a high silhouette score may be misleading. I am now much more cautious about "too good" numbers and try to examine the mechanism behind them before drawing conclusions.

### PCA 组件数到底多少才合适

关于 $n\_components$ 的敏感性分析，可以说是我做得最直接、最有用的一组实验。我测试了 5 到 50 个组件，结果发现，保留更少的组件时，silhouette 反而更好：5 个组件时是 0.3639，20 个组件时是 0.2521，到 50 个组件时已经降到 0.1806。

所以，“保留更多方差”和“聚类效果更好”这两件事确实不是一回事，具体的平衡点要看数据。我最后选了 20 个组件（保留 67.41% 方差），因为它是一个比较折中的选择：不是任何单项指标下最好的，但整体上还算稳定，也比较能解释。这让我对 bias-variance trade-off 的理解比以前更具体了，不再只是一个理论概念。

> Regarding the sensitivity analysis of $n\_components$, it can be said that it is the most straightforward and useful set of experiments I have conducted. I tested 5 to 50 components, and the results showed that when fewer components were retained, the silhouette score was actually better: 0.3639 for 5 components, 0.2521 for 20 components, and it dropped to 0.1806 by 50 components.
> Therefore, "retaining more variance" and "better clustering effect" are actually two different things. The specific balance point depends on the data. Finally, I chose 20 components (retaining 67.41% of the variance), as it is a relatively balanced choice: it is not the best under any single metric, but it is overall stable and also relatively explanatory. This has allowed me to have a more specific understanding of the bias-variance trade-off, which was no longer just a theoretical concept.

> **英文修订补充（不替换原文）**
> The sensitivity analysis on $n\_components$ was one of the most direct and useful experiments in this project. I tested 5 to 50 components and found that retaining fewer components actually improved the silhouette score: 0.3639 at 5 components, 0.2521 at 20 components, and 0.1806 at 50 components.
> This suggests that "retaining more variance" and "achieving better clustering" are not equivalent objectives. The appropriate trade-off depends on the dataset. I ultimately selected 20 components (67.41% explained variance) as a compromise: not the best under any single metric, but reasonably stable and still interpretable overall. This made the bias-variance trade-off much more concrete for me, rather than a purely theoretical idea.

## 比我预想更难的地方

### 没有明显拐点的 K 值选择

Elbow 曲线真的很平，几乎看不出明显的拐角。很多教材里的例子都有一个很清楚的 elbow，但我的真实数据并不配合。我盯着它看了比应该有的时间更久，试图硬找出一个其实并不存在的弯折。

最后我还是改成把 silhouette 作为主要标准，把 elbow 当成辅助证据。这样做效果不错，K=7 成了 silhouette 的最优值，K=6 也很接近。现在回头看，这样处理其实更自然，只是当时我花了一些时间才愿意放弃“硬读” elbow。

> The elbow curve is very smooth, with hardly any obvious corners. Many examples in textbooks have a very clear elbow, but my actual data doesn't match. I stared at it for longer than necessary, trying to force out an actual bend that didn't exist.
> Ultimately, I decided to take "silhouette" as the main criterion and "elbow" as the supporting evidence. This approach worked well. The value of K became the optimal "silhouette" value at 7, and K=6 was also quite close. Looking back now, this handling method is actually more natural. It was just that it took me some time to be willing to give up "hardly reading" elbow.

> **英文修订补充（不替换原文）**
> The elbow curve was very flat, with no clear inflection point. Textbook examples often show a distinct elbow, but my real dataset did not. I spent longer than necessary trying to identify a bend that was not really there.
> In the end, I treated the silhouette score as the primary criterion and the elbow method as supporting evidence. This worked well: $K=7$ gave the best silhouette value, and $K=6$ was also close. In retrospect, this was a more natural decision process, though it took time to let go of forcing a visual elbow interpretation.

### 处理大量缺失值

有些营养列的缺失比例大约在 30% 到 70% 之间。最开始我试过把所有有缺失值的行都删掉，结果样本量直接从 2000 多掉到几百个。后来我改成只删除缺失比例超过 50% 的行，再对剩下的数据做距离加权 KNN 插补，最后保留了 497 个食品样本。我觉得这个折中方案明显更合理。

不过我也意识到，插补值本身仍然可能有问题。即便使用 KNN 插补，本质上你还是在用邻近食品的信息去“猜”缺失的营养值，而不是直接观察到它。对于某些特殊食品或者稀有微量营养素，这些估计可能还是不太准。我把这点写进了局限性里，但相比把缺失值全都简单塞成全局均值，这种做法还是更有说服力一些。

> The proportion of missing values in some nutritional columns ranges from approximately 30% to 70%. Initially, I tried to delete all rows with missing values, but as a result, the sample size dropped directly from over 2,000 to just a few hundred. Later, I changed the approach to only delete rows with a missing rate exceeding 50%, and then performed distance-weighted KNN interpolation on the remaining data. Finally, 497 food samples were retained. I believe this compromise solution is significantly more reasonable.
> However, I also realized that the interpolation values themselves might still have issues. Even when using KNN interpolation, essentially you are still using the information of nearby foods to "guess" the missing nutritional values, rather than directly observing them. For some special foods or rare trace nutrients, these estimations might still be not very accurate. I included this in the limitations, but compared to simply filling in the missing values with the global average, this approach is more convincing.

> **英文修订补充（不替换原文）**
> Some nutritional variables had missing-value rates of approximately 30% to 70%. I initially removed all rows containing missing values, but the sample size dropped from over 2,000 to only a few hundred. I then adopted a compromise strategy: remove only rows with more than 50% missingness, and apply distance-weighted KNN imputation to the remaining data. This retained 497 food samples and was clearly more reasonable.
> That said, imputed values can still be uncertain. Even with KNN imputation, missing nutrients are inferred from neighboring foods rather than directly observed. For atypical foods or rare micronutrients, these estimates may still be inaccurate. I noted this limitation explicitly, but compared with simple global-mean imputation, this approach is more defensible.
