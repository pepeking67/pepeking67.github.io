기존의 on-policy 알고리즘인 TRPO, PPO, A3C의 경우 높은 sample complexity를 가지고 있다. 이를 해결하기 위해 replay buffer를 통해 과거 데이터를 재활용할 수 있는 off-policy 방식을 사용하고자 하는데 behavior policy와 target policy의 분포가 달라 학습 안정성이 떨어진다는 문제점이 있다. 따라서 이를 완화하기 위해 objective function에 entropy maximization term을 추가한다. 이를 통해 같은 sample 시행 횟수에도 더 다양한 데이터를 수집할 수 있고, actor가 critic에 너무 의존하지 않도록 한다. 해당 논문에서는 이 entropy maximization 환경에서도 policy iteration이 수렴하는 것을 이론적으로 보이고자 한다.

참고로 actor critic 구조는 policy iteration을 기반으로 하는데 대규모 학습에서는 policy evaluation과 policy improvement 과정이 각각 수렴할 때까지 수행하는 것이 현실적으로 어렵기 때문에 actor와 critic을 동시에 최적화하는 방식을 사용한다. 저자들은 이러한 별도의 value network를 사용하는 것이 학습 안정성에도 도움이 된다고 설명한다.

기존의 대표적인 off-policy 모델인 DDPG와 다르게 stochastic actor를 사용한다. 또한 이전의 maximum entropy RL로는 soft Q-learning이 있는데, 이는 actor critic 구조라기 보다는 optimal Q function을 학습하고 actor가 이를 샘플링하는 역할을 수행한다.

$$
J(\pi)=\sum_{t=0}^{T}\mathbb{E}_{(s_t,a_t)\sim\rho_\pi}\left[r(s_t,a_t)+\alpha\mathcal{H}(\pi(\cdot\mid s_t))\right]\tag{1}
$$

where $\mathcal{H}(\pi(\cdot\mid s_t))=-\mathbb{E}_{a_t\sim\pi}[\log\pi(a_t\mid s_t)]$.

SAC는 이와 같은 엔트로피를 추가한 objective function을 사용한다. Temperature parameter는 이 엔트로피의 가중치를 조절한다.

Maximum entropy 환경에서 optimal policy를 학습하기 위한 알고리즘인 soft policy iteration의 수렴성을 먼저 tabular 환경에서 유도한다.

Maximum entropy 환경에서의 Bellman backup operator를 다음과 같이 정의한다.

$$
\mathcal{T}^{\pi}Q(s_t,a_t)\triangleq r(s_t,a_t)+\gamma\mathbb{E}_{s_{t+1}\sim p}[V(s_{t+1})]\tag{2}
$$

$$
V(s_t)=\mathbb{E}_{a_t\sim\pi}[Q(s_t,a_t)-\log\pi(a_t\mid s_t)]\tag{3}
$$

이 정의에 대한 lemma. 1을 정리할 수 있다.

Lemma. 1 (Soft Policy Evaluation): finite action space에서 $Q^{k+1}=\mathcal{T}^\pi Q^k$ 연산을 반복하면 $Q^k$는 $\pi$의 soft Q-function $Q^\pi$로 수렴한다.

Policy improvement 단계에서는 Q-function의 exponential을 목표로 policy를 개선한다.

$$
\pi_{\mathrm{new}}=\arg\min_{\pi'\in\Pi}D_{\mathrm{KL}}\left(\pi'(\cdot\mid s_t)\;\middle\|\;\frac{\exp(Q^{\pi_{\mathrm{old}}}(s_t,\cdot))}{Z^{\pi_{\mathrm{old}}}(s_t)}\right)\tag{4}
$$

Exponential을 목표로 하는 이유는 soft Q-function이 entropy를 포함하고 있기 때문에 이를 Lagrange multiplier를 사용하여 계산하면 위와 같은 수식이 나온다. (4)에서 Z는 정규화 수식이다.

이러한 improvement 방식은 monotonic하게 성능이 좋아지는데 이를 lemma로 나타낼 수 있다. Lemma. 2:

$$
Q^{\pi_{\mathrm{new}}}(s_t,a_t)\geq Q^{\pi_{\mathrm{old}}}(s_t,a_t)
$$

이러한 두 과정을 통해 정책 집합 $\prod$ 내에서 optimal mzximum entropy policy를 얻을 수 있다. 하지만 continuous action space에서는 정확한 계산이 어렵기 때문에 neural network를 사용하는데, 이것이 SAC이다. 이를 theorem. 1로 나타내면 다음과 같다.

$$
\begin{gathered}Q^{\pi^*}(s_t,a_t)\geq Q^\pi(s_t,a_t)\\[10pt]\forall\pi\in\Pi,\quad\forall(s_t,a_t)\in\mathcal{S}\times\mathcal{A}\end{gathered}
$$

Finite action space에서 soft policy evaluation과 soft policy improvement를 반복하면 위와 같이 optimal policy $\pi^*$로 수렴한다.

이를 통해 tabular setting에서 soft policy iteration이 잘 수행되는 것을 알 수 있다. 하지만 실제 continuous action sapce에서는 정확한 policy evaluation과 improvement를 수행할 수 없기 때문에 신경망을 통해 이를 근사한다.

(3)을 보면 continuous action space에서 기댓값을 제대로 계산할 수 없기 때문에 샘플링을 해야 한다. 이로 인해 학습이 불안정해질 수 있기 때문에 별도의 value network를 학습한다.

$$
J_V(\psi)=\mathbb{E}_{s_t\sim\mathcal{D}}\left[\frac{1}{2}\left(V_\psi(s_t)-\mathbb{E}_{a_t\sim\pi_\phi}[Q_\theta(s_t,a_t)-\log\pi_\phi(a_t\mid s_t)]\right)^2\right]\tag{5}
$$

이에 대한 SGD는 다음과 같다.

$$
\begin{aligned}\hat{\nabla}_\psi J_V(\psi)&=\nabla_\psi V_\psi(s_t)\\&\quad\cdot\left(V_\psi(s_t)-Q_\theta(s_t,a_t)+\log\pi_\phi(a_t\mid s_t)\right)\end{aligned}\tag{6}
$$

이후에 soft Bellman equation을 만족하도록 Q function을 학습한다. Target은 위에서 구한 value function을 사용하여 계산한다.

$$
J_Q(\theta)=\mathbb{E}_{(s_t,a_t)\sim\mathcal{D}}\left[\frac{1}{2}\left(Q_\theta(s_t,a_t)-\hat{Q}(s_t,a_t)\right)^2\right]\tag{7}
$$

$$
\hat{Q}(s_t,a_t)=r(s_t,a_t)+\gamma\mathbb{E}_{s_{t+1}\sim p}[V_{\bar{\psi}}(s_{t+1})]\tag{8}
$$

$$
\bar{\psi}\leftarrow\tau\psi+(1-\tau)\bar{\psi}
$$

이에 대한 SGD는 다음과 같다.

$$
\begin{aligned}\hat{\nabla}_\theta J_Q(\theta)&=\nabla_\theta Q_\theta(s_t,a_t)\\&\quad\cdot\left(Q_\theta(s_t,a_t)-r(s_t,a_t)-\gamma V_{\bar{\psi}}(s_{t+1})\right)\end{aligned}\tag{9}
$$

마지막으로 (4)에 따라 policy를 업데이트 한다.

$$
J_\pi(\phi)=\mathbb{E}_{s_t\sim\mathcal{D}}\left[D_{\mathrm{KL}}\left(\pi_\phi(\cdot\mid s_t)\;\middle\|\;\frac{\exp(Q_\theta(s_t,\cdot))}{Z_\theta(s_t)}\right)\right]\tag{10}
$$

이 때 gradient의 분산을 줄이기 위해 reparametrization trick을 사용한다.

$$
a_t = f_\phi(\epsilon_t;s_t) \tag{11}
$$

$D_{\mathrm{KL}}(p\|q)=\mathbb{E}_{x\sim p}[\log p(x)-\log q(x)]$임을 사용하여 다시 objective를 나타내면 다음과 같다. 이 때 partition function Z는 $\phi$에 의존하지 않기 때문에 생략한다.

$$
\begin{aligned}J_\pi(\phi)&=\mathbb{E}_{s_t\sim\mathcal{D},\,\epsilon_t\sim\mathcal{N}}\big[\log\pi_\phi(f_\phi(\epsilon_t;s_t)\mid s_t)\\&\qquad-Q_\theta(s_t,f_\phi(\epsilon_t;s_t))\big]\end{aligned}\tag{12}
$$

$$
\begin{aligned}\hat{\nabla}_\phi J_\pi(\phi)&=\nabla_\phi\log\pi_\phi(a_t\mid s_t)\\&\quad+\left(\nabla_{a_t}\log\pi_\phi(a_t\mid s_t)-\nabla_{a_t}Q_\theta(s_t,a_t)\right)\nabla_\phi f_\phi(\epsilon_t;s_t)\end{aligned}\tag{13}
$$

추가적으로 Q가 너무 커지는 것을 방지하기 위해 twin Q-networks 구조를 사용한다. 두 개의 Q 값 중 더 작은 값을 사용하여 actor의 policy update에 사용한다.

<image source="notion-file-block://4390ad69-a5f8-80d9-8181-cae3ace3d4c0/69f18871-6256-446f-92f8-689e00dc9cdb?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />

<p>
이처럼 V와 Q를 학습하는 critic과 이를 사용해서 policy를 업데이트하는 actor 구조를 사용한다. 
</p>

기존 On-policy 알고리즘의 높은 Sample Complexity를 해결하기 위해 Replay Buffer를 활용하는 Off-policy 학습 방식을 채택하고, 이로 인한 학습 불안정성을 완화하기 위해 Maximum Entropy Framework를 도입하였다. 이를 통해 target network의 분포가 달라 부정확한 학습이 이루어져 학습 안정성이 떨어지는 문제를 완화한다. 이러한 Framework에서 Soft Policy Iteration이 유한한 Action Space에 대해 최적 정책으로 수렴함을 이론적으로 증명하였으며, 이를 Continuous Action Space에 적용할 수 있도록 신경망 기반의 함수 근사를 통해 구현한 알고리즘이 SAC이다.
