이전 RL10 논문에서 봤듯이 Isaac gym과 같이 GPU 기반 simulation을 통해 데이터 수집 속도를 매우 빠르게 만들 수 있다. 기존 연구에서는 대규모 병렬 환경으로 확장하기 쉬운 on-policy 기반의 PPO와 같은 알고리즘을 사용했다. 하지만 off-policy의 경우 대규모 병렬 학습을 하면 적은 병렬 step만으로도 버퍼 전체가 교체되어 과거 데이터를 충분히 활용하기 어려울 수 있다. Replay buffer는 크기가 제한되어 있어 데이터를 너무 빠르게 수집하여 이를 충분히 학습하지 못하고 교체되는 것이다. 따라서 이 논문에서는 off-policy의 높은 sample efficiency를 유지할 수 있는 Parallel Q-learning(PQL)을 제시한다.

<p>
일반적인 actor-critic 알고리즘은 데이터 수집, critic update, policy update가 순차적으로 이루어진다. Off-policy 알고리즘의 경우 가장 최근 policy로 수집하지 않은 데이터도 학습에 사용할 수 있기 때문에 이 과정들을 동시에 진행할 수 있다. PQL은 세 가지 process로 구분한다. 
</p>

- Actor: 환경 상호작용, 데이터 수집
- P-learner: policy 학습
- V-learner: Q-function 학습

<columns>
<column ratio="50">
<image source="notion-file-block://4470ad69-a5f8-80bf-8ad4-f84a1ba02932/655ae865-aa00-4077-93ff-a57aa89851a5?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />
</column>
<column ratio="50">
<image source="notion-file-block://4470ad69-a5f8-80ae-87c9-f19981ea88b4/76361d82-c3ea-447d-a48d-5f3d423fc178?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />
</column>
</columns>

Actor는 local policy $\pi^a$를 사용하여 N개의 환경에서 동시에 데이터를 수집한다. V-learner에 전체 transition을 전달하고, P-learner에는 policy update에 필요한 $s_t$만 전달한다.

V-learner는 local replay buffer에서 샘플링하여 Q-function을 학습한다. 이 때 Bellman target을 계산할 때에는 P-learner에서 전달받은 local policy $\pi^v$를 사용한다.

<p>
P-learner는 local replay buffer에서 state를 샘플링하고, V-learner로부터 전달받은 Q-function을 사용하여 objective $\max_{\pi}\min_{i=1,2}Q_i(s_t,\pi(s_t))$을 최대화한다. 이렇게 학습된 policy parameter는 주기적으로 actor와 V-learner에 전달된다. 
</p>

<p>
각 process가 비동기적으로 진행되기 때문에 무조건 최대 속도로 실행하는 것이 항상 좋지 않다. 예를 들어 policy가 critic보다 훨씬 빠르게 업데이트되면 오래된 value function에 적응할 수 있다. 이를 위해 이 논문에서는 두 speed ratio를 정의한다. 
</p>

$$
\beta_{a:v}:=\frac{f_a}{f_v},\qquad
\beta_{p:v}:=\frac{f_p}{f_v}
$$

<p>
$f_a$는 환경의 rollout step 수로 actor가 action을 수행해서 transition을 수집하는 횟수이다. $f_v$와 $f_p$는 각각 critic update와 policy update 횟수이다. 이 논문에서는 각각의 ratio를 1:8고 1:2로 설정하여 데이터가 수집되는 횟수보다 critic과 policy를 업데이트하는 횟수를 많이 설정한다. 추가적으로 V-learner의 $\pi^v$가 최신 policy가 아니기 때문에 target policy 역할을 하여 따로 target policy network를 만들지 않는다. 
</p>

DDPG에서는 deterministic policy에 Gaussian noise를 추가하여 exploration을 수행한다.

$$
a_t=\max\left(\min\left(\pi(s_t)+\mathcal{N}(0,\sigma),a_u\right),a_l\right)
$$

<p>
이 때 $\sigma$를 통해서 exploration의 강도를 조절하는데 해당 논문에서는 하나의 최적 $\sigma$를 찾지 않고 범위 내에서 각 병렬 환경에서 서로 다른 크기의 mixed exploration noise를 사용한다. 
</p>

$$
\sigma_i=\sigma_{\min}+\frac{i-1}{N-1}(\sigma_{\max}-\sigma_{\min})
$$

<p>
실험적으로 DDPG 기반의 대규모 병렬 학습이 SAC보다 우수했는데, 그 이유를 stochastic policy 기반의 exploration보다 mixed exploration이 대규모 병렬 학습에 더 적합했을 거라고 추측한다. 
</p>

<p>
PPO보다 3배 빠른 학습 속도를 보였으며 특히 distributional critic을 사용했을 때 hand task에서 효과적이였다. 또한, 대규모 병렬 한경에서 replay buffer가 빠르게 교체되어 성능이 떨어지는 우려가 있었는데 실험에서 작은 replay buffer에서 초기 학습이 더 빨랐다. 이를 통해 저자들은 대규모 병렬 환경에서는 짧은 시간에도 충분히 다양한 데이터를 수집할 수 있기 때문에 replay buffer가 빠르게 교체되어도 괜찮았다고 예상하고, 작은 replay buffer가 오히려 학습 초기의 정보량이 적은 데이터를 빠르게 제거하여 학습에 도움이 된다고 추측한다. 또한 environment가 커질 때 critic update를 크게 하여 빠른 데이터 수집을 활용해야 함을 확인할 수 있었다. 
</p>

하지만 absolute joint position control과 같은 특정 환경에서는 mixed exploration이 성능을 악화시키고, extensive domain randomization이 적용된 환경에서는 학습의 이론적 안정성이 검증되지 않았다는 한계가 있다.

<p />
