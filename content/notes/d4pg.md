<p>
본 연구는 DDPG에 기반을 둔다. DDPG는 off-policy actor-critic 구조를 가지고 있으며 critic의 학습 과정을 개선하여 actor 업데이트의 품질을 향상시키고자 한다. 본 연구에서는 distributional critic을 사용한다. DDPG는 off-policy이기 때문에 experience를 수집하는 방식을 변경할 수 있다. 따라서 다수의 actor(distributed actors)를 병렬로 실행해서 모든 actor가 하나의 replay buffer에 experience를 저장하도록 하여 학습 시간을 줄일 수 있다. 
</p>

$$
\nabla_\theta J(\theta)\approx\mathbb{E}_\rho\left[\nabla_\theta\pi_\theta(\mathbf{x})\left.\nabla_{\mathbf{a}}Q_{\pi_\theta}(\mathbf{x},\mathbf{a})\right|_{\mathbf{a}=\pi_\theta(\mathbf{x})}\right]\tag{2}
$$

<p>
Deterministic policy gradient theorem에 따르면 위와 같이 objective function을 나타낼 수 있다. 
</p>

$$
(\mathcal{T}_\pi Q)(\mathbf{x},\mathbf{a})=r(\mathbf{x},\mathbf{a})+\gamma\mathbb{E}\left[Q(\mathbf{x}',\pi(\mathbf{x}'))\mid\mathbf{x},\mathbf{a}\right]\tag{3}
$$

$$
L(w)=\mathbb{E}_\rho\left[\left(Q_w(\mathbf{x},\mathbf{a})-(\mathcal{T}_{\pi_{\theta'}}Q_{w'})(\mathbf{x},\mathbf{a})\right)^2\right]\tag{4}
$$

<p>
(3)과 같이 Bellman operator를 사용하여 TD error를 계산하고 
</p>

여기서 target parameter $\theta', w'$는 각각 actor와 critic의 target이다. 각 target으로 TD error을 계산하고 이를 사용해서 critic의 loss를 계산하여 critic의 파라미터를 업데이트한다. 이것이 DDPG의 알고리즘 구조이다. 이러한 DDPG를 기반으로 다음과 같은 기법들을 추가적으로 적용한다.

첫 번째로, distributional critic update를 사용한다. Distributional critic은 return을 확률변수 $Z^\pi$로 정의하기 때문에 $Q^\pi(x,a)=\mathbb{E}[Z^\pi(x,a)]$이다. 따라서 distributional Bellman operator는 다음과 같이 정의할 수 있다.

$$
(\mathcal{T}_\pi Z)(x,a)=r(x,a)+\gamma\mathbb{E}\left[Z(x',\pi(x'))\mid x,a\right]\tag{5}
$$

이를 actor-critic 구조에서 사용하기 위해서 해당 분포를 $w$로 parametrization하고, 다음과 같은 loss function을 정의한다.

$$
L(w)=\mathbb{E}_\rho\left[d\left(\mathcal{T}_{\pi_{\theta'}}Z_{w'}(x,a),Z_w(x,a)\right)\right]\tag{6}
$$

<p />

이 때 parametrization의 경우 softmax function을 활용하여 $(p_1, \cdots, p_L)=\text{Softmax}(f_w(x,a))$와 같이 정의한다. 이제 기존의 DDPG의 actor update (2)를 action-value distribution $Q_w$로 바꾸면 다음과 같은 식을 얻을 수 있다.

$$
\begin{aligned}
\nabla_\theta J(\theta)
&\approx\mathbb{E}_\rho\left[
\nabla_\theta\pi_\theta(x)
\left.\nabla_a Q_w(x,a)\right|_{a=\pi_\theta(x)}
\right]\\
&=\mathbb{E}_\rho\left[
\nabla_\theta\pi_\theta(x)
\left.\mathbb{E}[\nabla_a Z_w(x,a)]\right|_{a=\pi_\theta(x)}
\right]\
\end{aligned}\tag{7}
$$

두 번째로 N-step return이다. 다음과 같이 Bellman operator에 n-step return을 사용하여 정의한다.

$$
\begin{aligned}
(\mathcal{T}_\pi^N Q)(x_0,a_0)
&=r(x_0,a_0)\\
&\quad+\mathbb{E}\left[
\sum_{n=1}^{N-1}\gamma^n r(x_n,a_n)
+\gamma^N Q(x_N,\pi(x_N))
\mid x_0,a_0
\right]
\end{aligned}\tag{8}
$$

<p>
마지막으로 distributed actor와 prioritized experience replay를 사용한다. Experience를 수집하는 과정을 분산시킨다. 동일한 replay table을 사용하는 K개의 actor를 사용하여 데이터를 샘플링하는 과정을 병렬화한다. Uniform distribution의 replay table이 아니라 $p_i$를 사용하는 prioritized replay table을 사용하는데, 이에 따라 sampling probability가 달라지는데 이를 그대로 사용하면 loss를 계산할 때 특정 데이터에 편향되어 학습된다. 이를 위해 importance sampling을 적용하여 편향을 보정해야 한다. $\frac{P_{\mathrm{uniform}}(i)}{P_{\mathrm{prioritized}}(i)}<br />=\frac{1/R}{p_i}<br />=\frac{1}{Rp_i}$을 가중치로 사용하여 critic update를 진행한다. 
</p>

<image source="notion-file-block://4440ad69-a5f8-8077-b438-f810e07d5768/7988e112-f511-47e9-a1d2-6cc72c58e171?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />

<image source="notion-file-block://4440ad69-a5f8-80bd-baa6-eb338f72fbf6/8f37a737-a1d9-477d-b539-df4c08524ef9?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />

<p>
Distributional critic은 humanoid run, acrobot, parkour와 같은 어려운 태스크에서 더 효과적인 것을 실험적으로 확인할 수 있었다. D4PG에서 prioritized experience replay를 사용해도 성능에 큰 변화는 없었다. 
</p>

이 논문은 DDPG를 기반으로 Distributional Critic을 도입하여 Return의 기댓값뿐만 아니라 확률분포 전체를 학습함으로써 Critic에 더욱 풍부하고 안정적인 학습 신호를 제공하고, 이를 통해 Actor의 Policy Gradient 품질을 개선하고자 하였다. 또한 Distributed Actors와 N-step Returns, Prioritized Experience Replay를 결합하여 학습 효율성과 성능을 향상시켰으며, 복잡한 Manipulation 및 Locomotion Task에서 우수한 성능을 달성하였다. 하지만 distributional critic을 사용했을 때 policy의 성능이 monotonic하게 향상된다는 이론적 근거는 제시하지 않았고, 결과적으로 성능 향상에 도움이 된 것을 확인하였다.
