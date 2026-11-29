

# Introduction

Prior VLA model is trained via supervised fine-tuining(<b>SFT</b>). Since there is some distribution shifts between training and test data, so SFT is susceptible to compounding errors. <b>RL fine-tuning</b> can enhance the semantic understanding and execution robustness over SFT by trial-and-error.

The scarcity of data decreases the VLA generalization and generalization to perturbations.

RL directly optimizes cumulative task rewards, exploring beyond little expert data. SFT tends to memorize training data, but RL fine-tuning can achieve better out-of-distribution performance. There is no systematic understanding how RL fine-tuning benefits to VLA generalization.

![](notion-file-block://4260ad69-a5f8-8097-aee2-c56eefd271c7/a5b69a8e-d947-4b47-8e69-55908df5ebec?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png)

# Backgrounds

## Problem formulation

Language-conditioned robotic task $`T \in \mathcal{T}`$ as a <b>Partially Observable Markov Decision Process(POMDP) </b><b>$`\mathcal{M}=(\mathcal{S}, \mathcal{A}, \mathcal{P}, R, \mathcal{O}, \mathcal{L}, P(s_0),\gamma)`$</b><b>.</b>

$`\mathcal{S}`$: robot and environment states.

$`\mathcal{A}`$: action space of controls.

Transitions follow $`s_{t+1} \sim \mathcal{P}(\cdot|s_t,a_t)`$.

Episodes start with an instruction $`l\sim \mathcal{L}_T`$ and initial state $`s_0 \sim P(s_0)`$.

$`R(s,l) \in \mathbb{R}`$: reward.

$`\mathcal{O}`$: observation space of sensor outputs.

Task $`\mathcal{T}`$ has natural language instructions $`\mathcal{L}_T \subset \mathcal{L}`$.

$`\gamma`$: discount factor.

The policy $`\pi_\theta`$ uses the last $`H`$ observations $`o_{t-H+1:t}`$ and the language instruction $`l`$ to output actions $`a_t \sim \pi_\theta(a_t|o_{t-H+1:t},l)`$, constructing trajectory $`\tau=(o_0,a_0, \cdots )`$.

## Supervised fine-tuning(SFT)

SFT is trained by expert-collected dataset $`\mathcal{D}_T=\{ (\tau^{(i)}, l^{(i)}) \}_{i=1}^N`$.

The <b>VLA policy</b> $`\pi_\theta`$ is trained to minimize:

$$
\mathcal{L}_\text{SFT}(\theta)=\sum_{(\tau^{(i)},l^{(i)})\in \mathcal{D}_T} \sum^{K_i-1}_{t=0} \ell_\text{SFT}(\hat{a}^{(i)}_t, a_t^{(i)}),\ \ \hat{a}_t^{(i)}=\pi_\theta(o_{t-H+1:t}^{(i)}, l^{(i)})
$$

## RL fine-tuning

for rewards, it minimizes negative discounted return:

$$
\mathcal{L}_\text{RL}(\theta)=-\mathbb{E}_{\tau\sim\pi_\theta}[\sum ^{M-1}_{t=0}\gamma^tR(s_t,l)]
$$

We can get policy gradient surrogate:

$$
\mathcal{L}_{\mathrm{PG}}(\theta)
= -\mathbb{E}_{\tau \sim \pi_\theta}
[
\sum_{t=0}^{M-1}
A_t^\pi \log \pi_\theta
(a_t \mid o_{t-H+1:t}, l)
]
$$

<details>
<summary>How to get surrogate PG loss.</summary>

Let $`h_t=(o_{t-H+1:t},l),\ r_t=R(s_t,l),\ G(\tau)=\sum^{M-1}_{t=0} \gamma^t r_t`$.

Then $`\mathcal{L}_\text{RL}(\theta)=-\mathbb{E}_{\tau\sim \pi_\theta}[G(\tau)]=-\int p_\theta(\tau)G(\tau) d\tau`$.

## Log-derivative trick

Differentiate by $`\theta`$, $`\nabla_\theta \mathcal{L}_\text{RL}(\theta)=-\int \nabla_\theta p_\theta(\tau) G(\tau) d\tau`$.

Since $`\nabla_\theta \log p_\theta(\tau)=\frac{\nabla_\theta p_\theta(\tau)}{p_\theta(\tau)}`$, $`\nabla_\theta p_\theta(\tau) = p_\theta(\tau) \nabla_\theta \log p_\theta(\tau)`$.

Thus $`\begin{aligned} \nabla_\theta \mathcal{L}_\text{RL}(\theta) &= -\int p_\theta(\tau)\nabla_\theta \log p_\theta(\tau) G(\tau) d\tau \\ &= -\mathbb{E}_{\tau \sim \pi_\theta}[G(\tau)\nabla_\theta \log p_\theta(\tau)]\end{aligned}`$.

## REINFORCE PG loss form

Note that $`p_\theta(\tau) = p(s_0) \prod ^{M-1}_{t=0} \pi_\theta(a_t|h_t)P(s_{t+1}|s_t,a_t)`$.

Then $`\log p_\theta(\tau) = \log p(s_0) + \sum^{M-1}_{t=0} \log \pi_\theta(a_t|h_t) + \sum^{M-1}_{t=0}\log P(s_{t+1}|s_t, a_t)`$.

Since only $`\sum^{M-1}_{t=0} \log \pi_\theta(a_t|h_t)`$ term depends on $`\theta,\ \nabla_\theta \log p_\theta(\tau)=\sum^{M-1}_{t=0} \nabla_\theta\log \pi_\theta(a_t|h_t)`$.

Therefore, $`\begin{aligned} \nabla_\theta \mathcal{L}_\text{RL}(\theta) &= -\mathbb{E}_{\tau \sim \pi_\theta}[G(\tau) \sum^{M-1}_{t=0} \nabla_\theta\log \pi_\theta(a_t|h_t)] \\ &= -\mathbb{E}_{\tau \sim \pi_\theta}[ \sum^{M-1}_{t=0} G(\tau)\nabla_\theta\log \pi_\theta(a_t|h_t)]\end{aligned}`$.

## Return using advantage

We only consider reward after $`t`$, replace $`G(\tau)`$ to $`\gamma^t G_t`$.

Note that $`Q^\pi(h_t, a_t)=\mathbb{E}_\pi[G_t|h_t, a_t]`$.

We can express $`\nabla_\theta \mathcal{L}_\text{RL}(\theta)=-\mathbb{E}_{\tau\sim\pi_\theta}[\sum^{M-1}_{t=0} \gamma^t Q^\pi (h_t, a_t)\nabla_\theta \log \pi_\theta(a_t|h_t)]`$.

Since $`Q^\pi`$ has high variance, we subtract baseline $`V^\pi(h_t)`$.

Note that $`A^\pi(h_t, a_t)=Q^\pi(h_t, a_t)-V^\pi(h_t),\ V^\pi(h_t)=\mathbb{E}_{a_t\sim \pi}[Q^\pi(h_t, a_t)]`$.

Thus $`\nabla_\theta \mathcal{L}_\text{RL}(\theta)=-\mathbb{E}_{\tau\sim\pi_\theta}[\sum^{M-1}_{t=0} \gamma^t A^\pi (h_t, a_t)\nabla_\theta \log \pi_\theta(a_t|h_t)]`$.

## PG surrogate

Since parameter is updated by gradient: $`\theta_\text{new}=\theta_\text{old}-\alpha \nabla_\theta \mathcal{L}_\text{RL}(\theta_\text{old})`$, we want to construct surrogate loss which is same at gradient level.

Consider $`\nabla_\theta \mathcal{L}_\text{RL}(\theta)`$ and we cannot get current trajectory and advantage function, so we construct surrogate loss as:

$$
\mathcal{L}_\text{PG}(\theta)=-\mathbb{E}_{\tau\sim\pi_{\theta_\text{old}}}[\sum^{M-1}_{t=0} \gamma^t A^{\pi_{\theta_\text{old}}}_t\log \pi_\theta(a_t|h_t)]
$$

We can see that gradients are same at $`\theta = \theta_\text{old}`$.

$`\gamma^t`$ is omitted in the paper.
</details>

## VLA models

We use [<b>OpenVLA</b>](/p/9f70ad69a5f8831d9a498197018cb112?v=59d0ad69a5f883b0862508d57fc1e503&pvs=25) and it receives a <b>single</b> RGB image $`o_t`$, so $`H=1`$.

# Effective RL fine-tuning of VLA models

![](notion-file-block://4260ad69-a5f8-8006-9419-f36880b78a2a/c7ffa5f3-1d59-4aa1-b9d1-ab39b5a46fa3?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png)

## RL algorithms: PPO, GRPO, DPO

- <b>PPO</b>: on-policy updates. Open-Reasoner-Zero(<b>ORZ</b>) disabling Generalized Advantage Estimation(<b>GAE</b>) can boost performance when fine-tuning large models. So we compare PPO and PPO-ORZ.
- <b>GRPO</b>: directly computes advantages <b>without explicit value estimation</b>. $`\hat{A}^i_t=\frac{r^i-\text{mean}(\bold{r})}{\text{std}(\bold{r})}`$.
- <b>DPO</b>: uses offline datasets with pairwise preferences. Since contrastive trajectories from same initial state in robotic tasks is difficult, we infer <b>trajectory-level</b> preferences.

In Fig. 3b, We can see that PPO outperforms GRPO. GRPO is used in DeepSeekMath to reduce computational costs. In <b>LLM</b>, continuous physical interaction with an external environment is not required, and effective learning can be achieved by comparing the <b>final rewards</b>. In contrast, in robotic tasks, each action changes the state of the physical environment. Since GRPO with outcome supervision assigns the same advantage to all timesteps within a trajectory, it is difficult to precisely evaluate the contribution of individual actions. <b>PPO</b>, on the other hand, estimates the value of each state using a critic and computes <b>timestep-specific advantages</b>, enabling more fine-grained credit assignment.

In addition, DPO uses <b>sparse state-based reward</b>, so it is difficult to distinguish between the quality of different trajectories and distribution shifts between offline dataset and interactive execution. Thus PPO outperforms DPO.

## Design factors of PPO

### Shared actor-critic backbone

![](notion-file-block://4270ad69-a5f8-806c-9f8c-fa13424d636e/4446e5ef-9313-4ed5-b144-1328844b0f23?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png)

We treat VLA as <b>actor</b> and attach <b>critic</b> estimating the state value. To make architecture more compact, the actor and critic share the transformer backbone. We use 3-layer MLP value head with hidden vector $`h^0`$. At Fig. 4b, we can see that embedding $`h^0`$ outperforms $`h^n`$ and concatenation $`[h^0, \cdots, h^n]`$. Compare to individual transformer backbone critic architecture, our model is 35% faster and 83% less VRAM(81.3GB vs 44.4GB).

![](notion-file-block://4270ad69-a5f8-802f-bf7f-c1bbf27ad3aa/e8125f8c-2bb5-41e5-98be-640737c62220?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png)

### VLA warm-up




 It show poor performance of OXE dataset(OpenVLA checkpoint) on our benchmark, so we warm up using Octo-Small and motion planner. The warm up model reaches convergence with 50% fewer steps(Fig 5a).




### Minimal PPO epoch

Update-to-data ratio is how many updates compare to data. In PPO, this ratio is PPO epoch hyperparameter. As in Fig. 5b, 5c, we can see that more PPO epoch yields no gains.

# Experiments

![](notion-file-block://4270ad69-a5f8-80c3-aeaa-e410e92bc072/eb210e89-a7dd-4f1b-a4fb-8c714096be23?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png)

In Fig. 6a, 6b, after 16k trajectories, performance does not improve. So we use 16k-trajectory SFT checkpoint as the baseline.

## Performance between RL and SFT

We can see that RL outperforms SFT after 0.4M environment steps on OOD task(Fig. 6d).

The performance drop is $`P=\frac{\text{OOD}-\text{IND}}{\text{IND}}`$, where $`\text{IND}`$ means in-distribution performance. So performance drop measures how much a model's performance decreases in a new environment compared to its performance in the original environment.

![](notion-file-block://4270ad69-a5f8-80df-8d48-e4fb2aedfe33/c7dce06d-ce52-4aa8-80aa-4805f46ecb9c?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png)

## RL’s contributions to generalization

![](notion-file-block://4270ad69-a5f8-8029-9d53-dbe866dba030/455f8032-fa5b-441c-9694-a7d35e401678?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png)

![](notion-file-block://4270ad69-a5f8-8053-bad5-c052b286d71f/a6101510-31d1-44bd-8679-2c150e46b76d?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png)

With unseen objects in Semantics, RL’s trial-and-error experience makes perform fine-grained control.

![](notion-file-block://4270ad69-a5f8-8091-9402-f3dff49706a3/ca155e2d-abff-48d6-9a7d-697bcacbe449?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png)

RL trajectories span broader workspace than SFT, this wider coverage is a key generalization on Execution tasks.

# Limitations

1. We rely on motion planner demonstrations for SFT, which may not fully capture the variability.
2. We only evaluate pick-and-place task.
3. All experiments are conducted in simulation.



