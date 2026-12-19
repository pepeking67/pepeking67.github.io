Q-learning은 Q-value를 최대화하는 과정에서 실제보다 높은 값을 선택하는 overestimation bias가 있다. 그리고 TD error term에서는 이 값을 사용해 새로운 추정값을 계산하기 때문에 오차가 누적된다는 문제가 있다. Double DQN의 경우 action의 선택과 평가를 서로 다른 네트워크에서 수행하여 maximization bias를 완화했는데, actor-critic 구조에서는 policy가 천천히 변화하기 때문에 현재 네트워크와 target 네트워크의 value estimation이 비슷하게 유지된다. 따라서 double DQN과 같은 방식을 actor critic 구조에도 적용하기 힘들다. 그래서 독립적으로 두 개의 critic 네트워크를 학습하는 구조를 설계한다. 분산이 크다면 다시 maximization bias가 발생할 수 있기 때문에 clipped double Q-learning을 사용한다. 두 critic의 추정값 중 작은 값을 사용하는데, 이는 과소 추정된 action은 TD learning 과정에서 이 오차가 누적되지 않기 때문에 과소 추정을 허용하는 것이다.

<p>
TD3는 DDPG를 기반으로 한다. 
</p>

$$
\nabla_\phi J(\phi)=\mathbb{E}_{s\sim p_\pi}\left[\left.\nabla_a Q^\pi(s,a)\right|_{a=\pi(s)}\nabla_\phi\pi_\phi(s)\right]\tag{1}
$$

$$
Q^\pi(s,a)=r+\gamma\mathbb{E}_{s',a'}[Q^\pi(s',a')],\quad a'\sim\pi(s').\tag{2}
$$

<p>
Target network는 action과 TD 값을 계산하기 위해 사용된다. 
</p>

$$
y=r+\gamma Q_{\theta'}(s',a'),\quad a'\sim\pi_{\phi'}(s'),\tag{3}
$$

이 두 target network는 critic update에 사용된다.

<image source="notion-file-block://43b0ad69-a5f8-8066-a87f-e13f59cb517d/dcafc887-64f5-4f79-a880-f2e0f7a9ff72?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />

Discrete action space에서는 명시적인 Bellman optimization equation을 사용하기 때문에 과대 추정의 발생 원인이 명확하다. 하지만 continuous action space에서의 actor-critic 구조는 gradeint를 통해 policy를 업데이트 하기 때문에 과대 추정이 발생하는 지 명확하지 않다. 이 논문의 저자들은 deterministic policy gradient 환경에서 이런 과대 추정이 발생할 수 있음을 보이고 이를 해결할 수 있는 clipped double Q-learning 방식을 제안한다.

$$
\begin{aligned}\phi_{\mathrm{approx}}&=\phi+\frac{\alpha}{Z_1}\mathbb{E}_{s\sim p_\pi}\left[\nabla_\phi\pi_\phi(s)\left.\nabla_a Q_\theta(s,a)\right|_{a=\pi_\phi(s)}\right]\\\phi_{\mathrm{true}}&=\phi+\frac{\alpha}{Z_2}\mathbb{E}_{s\sim p_\pi}\left[\nabla_\phi\pi_\phi(s)\left.\nabla_a Q^\pi(s,a)\right|_{a=\pi_\phi(s)}\right]\end{aligned}\tag{4}
$$

$$
\mathbb{E}[Q_\theta(s,\pi_{\mathrm{approx}}(s))]\geq\mathbb{E}[Q_\theta(s,\pi_{\mathrm{true}}(s))].\tag{5}
$$

$$
\mathbb{E}[Q^\pi(s,\pi_{\mathrm{true}}(s))]\geq\mathbb{E}[Q^\pi(s,\pi_{\mathrm{approx}}(s))].\tag{6}
$$

이 때 $\mathbb{E}[Q_\theta(s,\pi_{\mathrm{true}}(s))]\geq\mathbb{E}[Q^\pi(s,\pi_{\mathrm{true}}(s))]$인 경우에 (5)와 (6)에 의해

$$
\mathbb{E}[Q_\theta(s,\pi_{\mathrm{approx}}(s))]\geq\mathbb{E}[Q^\pi(s,\pi_{\mathrm{approx}}(s))].\tag{7}
$$

이를 통해 critic network를 통해 학습한 policy가 실제 가치보다 높게 평가될 수 있음을 보일 수 있다. 이는 DDPG 모델에서 실험적으로도 확인할 수 있었고, 해당 논문의 clipped double Q-learning을 적용하면 이러한 과대 추정이 크게 감소하는 것을 관찰할 수 있었다.

<image source="notion-file-block://43b0ad69-a5f8-80c3-bbe3-eafd928fca84/6cb68572-4dcb-4f61-b28c-dec0d81005b0?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />

기존의 double DQN을 생각해보면 별도의 두 value 추정량을 계산하고 하나의 추정량을 통해 선택한 action을 다른 추정량이 평가를 한다. 이를 actor-critic에도 적용을 하면 TD target을 계산할 때 target policy 대신에 current policy를 사용할 수 있다.

$$
y=r+\gamma Q_{\theta'}(s',\pi_\phi(s')).\tag{8}
$$

하지만 actor-critic에서는 policy가 점진적으로 바뀌기 때문에 이 두 네트워크의 추정값은 매우 유사하여 이러한 방식으로는 과대 추정 문제를 해결하기 어렵다.

대신에 두 쌍의 actor와 critic을 구성하고 각 actor는 대응하는 critic으로 최적화하고, critic은 TD target을 계산할 때 다른 쌍의 critic을 사용한다.

$$
\begin{aligned}y_1&=r+\gamma Q_{\theta'_2}(s',\pi_{\phi_1}(s'))\\y_2&=r+\gamma Q_{\theta'_1}(s',\pi_{\phi_2}(s')).\end{aligned}\tag{9}
$$

<image source="notion-file-block://43b0ad69-a5f8-8062-9245-d6f5a38def11/54730404-5772-47a0-9556-c78df4eb3130?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />

이 방식을 통해 double DQN보다 과대 추정을 크게 감소시킨 것을 확인할 수 있었다.

<p>
하지만 두 critic은 서로의 추정값을 학습 목표로 하고, 동일한 replay buffer를 사용하기 때문에 완전히 독립적이라고 보기 힘들다. 따라서 일부 state에 대해 $Q_{\theta_2}(s,\pi_{\phi_1}(s))>Q_{\theta_1}(s,\pi_{\phi_1}(s))$와 같은 상황이 발생할 수 있다. 이는 이미 과대 추정된 $Q_{\theta_1}$보다 더 큰 값을 추정하여 과대 추정을 악화하는 결과를 초래한다. 이를 방지하기 위해 $Q_{\theta_1}$을 $Q_{\theta_2}$의 상한으로 설정하는 clipped double Q-learning을 제안한다. 
</p>

$$
y_1=r+\gamma\min_{i=1,2}Q_{\theta'_i}(s',\pi_{\phi_1}(s')).\tag{10}
$$

이를 통해 기존 Q-learning보다 더 큰 추정값을 사용하지 않기 때문에 추가적인 과대 추정을 억제할 수 있다. 하지만 이 방식은 오히려 과소 추정을 야기할 수 있는데 과소 추정은 policy update를 통해 전파되지 않기 때문에 과대 추정보다 영향력이 작다고 저자들은 예상한다.

실제로 알고리즘은 계산 비용을 줄이기 위해 하나의 actor만 사용한다.

<image source="notion-file-block://43b0ad69-a5f8-8085-8b12-c4945c86707a/ed55d385-b3c1-4745-b3e2-7a281114e1a3?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />

<p>
과대 추정 문제와 별개로 추정값의 분산은 추가적인 방법이 필요하다. 
</p>

첫 번째로 target networks와 delayede policy updates를 사용한다. Target network를 통해 안정적인 학습 목표를 제공한다. Target network를 빠르게 업데이트 하면 학습이 불안정해질 수 있기 때문에 critic이 충분히 업데이트한 후 actor를 업데이트하는 방식을 사용한다.

<p>
두 번째로 target policy smoothing regularization을 사용한다. Deterministic policy는 Q function의 첨점에 과적합할 수 있기 때문에 이를 해결하기 위해 유사한 action은 유사한 Q value를 가진다는 가정에 기반한 정규화 기법을 제시한다. 
</p>

$$
\begin{aligned}y&=r+\gamma Q_{\theta'}(s',\pi_{\phi'}(s')+\epsilon),\\\epsilon&\sim\operatorname{clip}(\mathcal{N}(0,\sigma),-c,c)\end{aligned}\tag{14}
$$

Target action 주변의 action들의 Q value들도 함께 고려하는 것이다.

<image source="notion-file-block://43b0ad69-a5f8-80b7-8437-d438b78c9bda/7997e7f5-6ee4-4594-86ff-c2f3d5b90016?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />

이 방식을 clipped double Q-learning과 결합하여 최종적인 TD target을 구하면 다음과 같다.

$$
\begin{aligned}y&=r+\gamma\min_{i=1,2}Q_{\theta'_i}(s',\pi_{\phi'}(s')+\epsilon),\\\epsilon&\sim\operatorname{clip}(\mathcal{N}(0,\sigma),-c,c)\end{aligned}\tag{15}
$$

<image source="notion-file-block://43b0ad69-a5f8-805c-bfe9-d989e7d160fa/18632ab2-40a2-4ae6-98e4-d94142c30841?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />

- <b>DP:</b> Delayed Policy Update
- <b>TPS:</b> Target Policy Smoothing
- <b>CDQ:</b> Clipped Double Q-learning
- <b>AHE:</b> Architecture, Hyperparameter and Exploration 개선

위 4가지를 기준으로 ablation study를 진행했을 때 다음과 같다.

<image source="notion-file-block://43b0ad69-a5f8-809c-a230-c9535171ff61/f521d48b-981e-434c-b893-a8570a4f940b?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />

<image source="notion-file-block://43b0ad69-a5f8-8069-87d3-db78324fb723/c181fffc-acc6-48eb-a4cf-f814edd90caa?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />

CDQ의 경우 ANT에서는 매우 효과적이였지만 HalgCheetah에서는 오히려 제거하는 것이 소폭 개선되는 것을 확인할 수 있었다. 이를 통해 과대 추정 문제가 모든 환경에서 동일한 수준으로 성능에 미치는 것은 아니라는 것을 확인할 수 있었다.

전반적으로 bias와 variance를 함께 제어하는 것이 DDPG의 학습 성능을 개선할 수 있음을 실험적으로 확인할 수 있었다.
