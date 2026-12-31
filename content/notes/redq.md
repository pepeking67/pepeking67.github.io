Deep RL의 주요 문제점 중 하나는 sample complexity인데, 특히 로봇과 같이 환경과의 상호작용에 많은 비용이 발생하는 경우 sample efficiency가 중요하다. 당시 SOTA(State of the art) 알고리즘인 MBPO는 model-based RL로 상대적으로 model-free 알고리즘에 비해 높은 sample efficiency를 가진다. 저자들이 집중한 개념이 UTD(Update-to-data ratio)이다.

$$
G = \frac{\text{\# of gradient updates}}{\text{\# of environment interactions}}
$$

MBPO의 경우 dynamics model을 학습해 이를 통해 생성된 데이터를 기반으로 추가적인 업데이트를 하여 20\~40 정도의 UTD를 가진다. 따라서 저자들은 model-free에서도 UTD를 증가시키면 높은 sample efficiency를 가질 것이라고 추측한다. 하지만 기존의 model-free 알고리즘에서 단순히 UTD를 증가시키면 Q-function 추정 오차로 인해 학습이 불안정해진다. 이를 해결하기 위해 다음 3가지 요소를 사용한다.

- High UTD: 수집한 데이터를 활용한다.
- Ensemble of Q-functions: Q-value 추정의 분산을 감소시킨다.
- Randomized in-target minimization: 과대추정과 과소추정을 조절한다.

이를 Randomized Ensembled Double Q-learning(REDQ)라고 제시한다.

REDQ는 SAC를 기반으로 구현한다. SAC는 두 개의 critic 중 작은 Q-value를 사용하여 TD target을 계산하는데 REDQ에서는 N개의 critic을 사용하고 업데이트할 때마다 무작위로 M개 선택하여 최솟값을 계산한다.

$$
y=r+\gamma\left(\min_{i\in\mathcal{M}}Q_{\phi_{\mathrm{targ},i}}(s',\tilde{a}')-\alpha\log\pi_\theta(\tilde{a}'\mid s')\right),\quad \tilde{a}'\sim\pi_\theta(\cdot\mid s')
$$

<p>
모든 critic이 이 TD target을 공유하는데 이를 사용하여 N개의 critic을 모두 업데이트한다. 
</p>

$$
\nabla_{\phi_i}\frac{1}{|\mathcal{B}|}\sum_{(s,a,r,s')\in\mathcal{B}}\left(Q_{\phi_i}(s,a)-y\right)^2
$$

Target network는 N개 각각 soft update를 실행한다. 위 critic update 과정을 한 번의 환경 상호작용마다 G번 반복한다.

<p>
Actor의 경우 N개의 critic의 평균 Q-value를 사용하여 업데이트한다. 
</p>

$$
\nabla_\theta\frac{1}{|\mathcal{B}|}\sum_{s\in\mathcal{B}}\left(\frac{1}{N}\sum_{i=1}^{N}Q_{\phi_i}(s,\tilde{a}_\theta(s))-\alpha\log\pi_\theta(\tilde{a}_\theta(s)\mid s)\right),\quad \tilde{a}_\theta(s)\sim\pi_\theta(\cdot\mid s)
$$

이 actor update는 critic을 G번 업데이트한 후 한 번 업데이트 한다.

<image source="notion-file-block://4470ad69-a5f8-805a-8e4b-ec4a6a310a9c/e83cbb3e-2cf7-473a-b894-a22894039423?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />

<p>
과대/과소평가의 bias를 측정했을 때, REDQ가 단순히 SAC의 UTD를 증가시킨 것에 비해 평균과 표준편차가 작은 결과를 얻었는데, 이 때 평균 bias가 작아도 표준편차가 크면 학습 성능이 떨어지는 것을 확인할 수 있었다. M이 작으면 과대평가가, 너무 커지면 과소 평가가 발생하기 때문에 M 값을 통해 bias를 조절할 수 있다. 
</p>

$$
Y_{M,N}=r(s,a)+\frac{\gamma}{\binom{N}{M}}\sum_{\substack{B\subset\mathcal{N}\\|B|=M}}\max_{a'}\min_{j\in B}Q_j(s',a')
$$

<p>
위와 같이 M을 고정하고 계산했을 때, $\lim_{N\to\infty}\operatorname{Var}(Y_{M,N})=0$이므로, N을 증가시키면 target의 분산을 감소시킬 수 있다. 
</p>

Sample efficiency는 높지만 해당 논문에서는 10개의 critic을 20번씩 업데이트하여 연산 비용이 커서 학습 시간이 긴 한계가 있었다. 또한 Mujoco로만 실험을 진행하여 humanoidBench와 같은 dexterous 태스크에 대한 검증이 필요하다.
