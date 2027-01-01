이전 REDQ 논문은 대규모 Q-function ensemble을 통해 model-free 알고리즘에서도 높은 sample efficiency를 가질 수 있도록 하였다. 하지만 연산 비용이 매우 크다는 단점이 있다. REDQ는 높은 UTD에서 발생하는 observation bias 문제를 Q-function ensemble로 해결했는데 이는 10개의 Q-function을 계산해야 하기 때문에 연산 비용이 매우 크다. 저자들은 이 ensemble의 역할을 model uncertainty를 Q-target에 반영하는 것으로 해석한다. 따라서 이를 위해 ensemble 대신에 dropout을 사용하여 적은 수의 Q-function만으로도 비슷한 성능을 달성할 수 있는 DroQ를 제시한다.

DroQ는 SAC와 마찬가지로 maximum entropy RL framework를 사용하는데 다음과 같은 objective를 사용한다.

$$
\max_{\pi}\mathbb{E}_{\pi}\left[\sum_{t=0}^{\infty}\gamma^t\left(r_t+\alpha\mathcal{H}(\pi(\cdot\mid s_t))\right)\right]
$$

저자들은 REDQ의 N개의 critic 중 M개를 선택하여 ensemble 하는 것을 model uncertainty를 반영하는 과정으로 새롭게 해석한다. 기존의 ensemble 식을 적분식으로 나타내면 다음과 같다.

$$
\mathbb{E}_{\bar{\phi}_1,\ldots,\bar{\phi}_M}\left[\min_{i=1,\ldots,M}Q_{\bar{\phi}_i}(s',a')\right]=\int\min_{i=1,\ldots,M}Q_{\bar{\phi}_i}(s',a')\prod_{i=1}^{M}p(\bar{\phi}_i)d\bar{\phi}_i
$$

이 때 p는 Q-function parameter 분포인데 이를 ensemble $q_\text{en}$으로 근사하면 다음과 같은 식을 얻을 수 있다.

$$
\begin{aligned}&\mathbb{E}_{\bar{\phi}_1,\ldots,\bar{\phi}_M}\left[\min_{i=1,\ldots,M}Q_{\bar{\phi}_i}(s',a')\right]\\&\approx\int\min_{i=1,\ldots,M}Q_{\bar{\phi}_i}(s',a')\prod_{i=1}^{M}q_{\mathrm{en}}(\bar{\phi}_i)d\bar{\phi}_i\\&\approx\min_{i\in\mathcal{M}}Q_{\bar{\phi}_i}(s',a')\end{aligned}
$$

즉, REDQ의 여러 Q-function을 학습하고 그 중 일부를 선택하는 과정이 model uncertainty를 고려하여 target을 계산하는 것으로 해석할 수 있다.

저자들은 여기서 dropout이 적용된 분포 $q_\text{dr}$을 적용한다.

$$
\begin{aligned}&\mathbb{E}_{\bar{\phi}_1,\ldots,\bar{\phi}_M}\left[\min_{i=1,\ldots,M}Q_{\bar{\phi}_i}(s',a')\right]\\&\approx\int\min_{i=1,\ldots,M}Q_{\bar{\phi}_i}(s',a')\prod_{i=1}^{M}q_{\mathrm{dr}}(\bar{\phi}_i)d\bar{\phi}_i\\&\approx\min_{i=1,\ldots,M}Q_{\mathrm{Dr},\bar{\phi}_i}(s',a')\end{aligned}
$$

<p>
Dropout을 통해 동일한 파라미터를 가지는 네트워크도 서로 다른 subnetwork를 통해 다양한 Q-function을 얻을 수 있고 이를 통해 model uncertainty를 부여할 수 있다. 이를 통해 적은 수의 critic으로도 충분한 uncertainty를 반영할 수 있고, 논문에서는 2개의 dropout critic을 사용한다. 
</p>

<image source="notion-file-block://4480ad69-a5f8-801f-b50f-f0de21b74e83/c99db676-a1ed-4e2d-a4a6-8b107e559819?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=11743.jpg" />

<p>
전반적인 업데이트 과정은 REDQ와 동일하며 critic update에서 2개의 dropout critic을 전부 사용한다. 
</p>

REDQ와 비교했을 때 2배 이상 빠른 속도로 학습하며 비슷한 sample efficiency를 보인다. 또한 dropout과 layer normalization을 같이 사용했을 때 성능이 매우 향상되는 것을 확인할 수 있었다. 저자들은 layer normalization이 dropout으로 인해 발생하는 학습 불안정성을 억제해 주기 때문이라고 주장한다.

대규모 병렬 Q-function 학습과 dropout을 통한 학습이 같은 uncertainty 효과를 반영하는 지 이론적으로 검증되지 않았다. 또한 높은 UTD를 유지하기 때문에 반복적인 gradient update로 인해 계산 비용이 높다는 한계가 있다.
