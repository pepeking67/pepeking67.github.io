<p>
기존의 REDQ와 DroQ는 높은 UTD를 사용하여 sample efficiency를 높였지만 한 번 환경과 상호작용할 때마다 20번 gradient update를 수행하기 때문에 많은 계산 비용이 필요하다. Supervised learning에서는 batch normalization이 학습을 가속하는 데 효과적이였지만 off-policy 알고리즘에서는 학습이 불안정해지는 현상이 있었다. 저자들은 이 문제의 원인을 분석하여 batch normalization을 활용하여 target network를 제거하여 알고리즘의 구조를 단순화하면서 sample efficiency와 computational efficiency를 동시에 개선하고자 한다. 
</p>

<p>
CrossQ는 maximum entropy RL인 SAC를 기반으로 한다. 
</p>

$$
Q(s,a)=\mathbb{E}_{\pi,P}\left[\sum_{t=0}^{\infty}\gamma^t\left(r_t-\alpha\log\pi(a_t\mid s_t)\right)\mid s_0=s,a_0=a\right]
$$

<p>
SAC에서 두 개의 critic을 사용하고 TD target을 계산할 때 두 Q-value 중 작은 값을 선택하는 clipped double Q-learning을 통해 observation bias를 완화했는데, CrossQ도 이러한 방식을 사용한다. 
</p>

CrossQ는 한 번의 gradient update 자체가 더 효과적인 학습을 할 수 있도록 만드는 것에 집중한다. SAC에서는 target network를 사용하여 Q-value의 급격한 변화를 억제하며 학습을 안정적으로 만들지만, 최신 학습 결과가 TD target에 반영하는 것을 지연시킨다. 저자들은 이러한 지연 때문에 학습 속도가 저하된다고 판단한다. 저자들은 실험을 통해 ReLU만 사용할 때 target network를 제거하면 학습이 발산하고, bounded activation function이나 feature normalization을 사용하면 target network를 제거해도 발산하지 않는 것을 확인했다. CrossQ에서는 이러한 관찰을 바탕으로 target network를 제거한다. 하지만 이론적인 안정성이 보장된 것은 아니다.

일반적인 critic loss는 다음과 같다.

$$
\mathcal{L}_\theta=\left[Q_\theta(S,A)-(r+\gamma Q_{\theta'}(S',A'))\right]^2
$$

<p>
여기서 두 state-action batch가 서로 다른 분포를 가지는데, 이 구조에서 batch normalization을 적용하면 (S,A)의 통계량을 얻고 이를 target network에도 사용하여 batch normalization이 추정한 통계량과 실제 입력 데이터의 분포가 일치하지 않는 문제가 발생한다. 저자들은 이것이 기존의 off-policy RL에서 batch normalization의 성능이 떨어지는 원인이라고 분석한다. 
</p>

<p>
Target network를 제거하면 현재 Q-value와 다음 Q-value를 동일한 critic으로 계산할 수 있기 때문에 두 batch를 concatenate한 후 forward pass로 처리하면 batch normalization이 두 입력 분포가 적절히 혼합된 데이터로 통계량을 계산할 수 있다. 이 때 두 입력의 분포가 동일한 것이 아니다. 각각 과거와 현재의 policy가 action을 생성하기 때문에 두 분포가 다르다. CrossQ는 이를 모두 고려한 후 batch normalization을 수행하여 분포 불일치 문제를 완화한 것이다. 
</p>

$$
Q_\theta\left(
\begin{bmatrix}
S_t\\
S_{t+1}
\end{bmatrix},
\begin{bmatrix}
A_t\\
A_{t+1}
\end{bmatrix}
\right)
=
\begin{bmatrix}
q_t\\
q_{t+1}
\end{bmatrix}
$$

<p>
CrossQ는 다음과 같은 loss를 사용한다. 
</p>

$$
\mathcal{L}_\theta=\left(q_t-r_t-\gamma\left.q_{t+1}\right|_{\mathrm{sg}}\right)^2
$$

<p>
여기서 $| \cdot |_\text{sg}$는 stop gradient로 TD target을 계산할 때 동일한 critic을 사용하는 데 이 때 gradient가 전파되지 않도록 한다. 
</p>

<p>
CrossQ는 UTD=1임에도 대부분의 환경에서 REDQ와 DroQ와 비슷한 sample efficiency를 달성했으며 학습속도는 4배 빨랐다. 또한 TD3에 SAC 대신 CrossQ를 적용했을 때 더 높은 성능을 보였다. 
</p>

<p>
또한 기존 REDQ와 DroQ에서는 높은 UTD에서 Q-function estimation bias를 제어하는 것이 중요하다고 생각했는데, CrossQ는 더 큰 estimation bias를 가지지만 더 높은 성능을 보였다. 이를 통해 저자들은 Q estimation bias와 최종 학습 성능 사이의 관계가 더 복잡하다고 주장한다. 
</p>

Batch normalization이 RL 학습의 안정성과 속도를 개선하는 이론적 분석이 부족했고, humanoid locomotion 환경에서 뛰어난 성능을 보였지만, 정교한 손 조작 등의 humanoidBench manipulation task에서도 동일한 효과를 가지는 지는 추가적인 검증이 필요하다.
