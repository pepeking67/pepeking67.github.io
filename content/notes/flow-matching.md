<table-of-contents color="gray" />

# Introduction

Many deep generative models are diffusion-based models. However, restricting diffusion models to simple, tractable diffusion processes limits the range of possible sampling probability paths, resulting in longer training times.

<p>
We consider the general and deterministic <b>Continuous Normalizing Flows(CNFs)</b>.<b> </b>CNFs can construct arbitrary probability path containing <b>diffusion processes</b>. Except for diffusion path, there is no scalable CNF training algorithm. 
</p>

The goal of this paper is to propose <b>Flow Matching(FM)</b> which is an <b>efficient simulation-free</b> algorithm to train CNF models.

Since target vector field is intractable, we use per-example training objective <b>Conditional Flow Matching(CFM)</b>, which provides same gradients.

Even on diffusion paths, FM performs more robust and stable training.

# Continuous Normalizing Flows

- <b>Probability density path</b>

$$
p:[0,1]\times \mathbb{R}^d \rightarrow \mathbb{R}_{>0}
$$

It is a time dependent probability density function, such that $\int p_t(x) dx = 1$

- <b>Time-dependent vector field</b>

$$
v:[0,1]\times\mathbb{R}^d \rightarrow \mathbb{R}^d
$$

A vector field $v_t$ can be used to construct a time-dependent diffeomorphic map, <b>flow</b> via ODE:

<callout icon="💡" color="gray_bg">
$\text{Def. (Flow)}$

$$
\phi:[0,1]\times\mathbb{R}^d \rightarrow \mathbb{R}^d, \text{ where }
$$

$$
\frac{d}{dt}\phi_t(x)=v_t(\phi_t(x)) \tag{1}
$$

$$
\phi_0(x)=x\tag{2}
$$
</callout>

<image source="notion-file-block://42b0ad69-a5f8-8052-853b-d159419607a3/c2cb2ce9-d23e-4773-b231-4e1c40b831e2?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />

Therefore, the <b>vector field</b> defines the <b>direction and velocity</b> at each time and position, while the <b>flow</b> describes the movement of points <b>along this vector field</b>.

<p>
[Neural ordinary differential equation(Chen et al. 2018)](https://arxiv.org/abs/1806.07366) proposed <b>Continuous Normalizing Flow(CNF)</b> modeling the <b>vector field as neural network</b> $v_t(x;\theta)$.  
</p>

A CNF transforms a simple prior density $p_0$ through the <b>push-forward equation</b>:

$$
p_t=[\phi_t]*p_0 \tag{3}
$$

$$
\text{where } [\phi_t]*p_0(x)=p_0(\phi^{-1}_t(x))\det \left[\frac{\partial \phi_t^{-1}}{\partial x}(x) \right] \tag{4}
$$

<toggle>
Derive (4)

Because the flow preserves probability mass, for initial point $z$ and $x=\phi_t(z)$,

$$
p_0(z)dz = p_t(x) dx
$$

$$
dz=\left| \det\left( \frac{\partial z}{\partial x} \right)\right| dx
$$

Thus $p_t(x)dx = p_0(\phi_t^{-1}(x))\left| \det\left( \frac{\partial \phi_t^{-1}}{\partial x} \right) \right| dx$.
</toggle>

If (3) is satisfied, we say $v_t$ <b>generate</b> a probability density path $p_t$.

Using <b>continuity equation</b>, we can test whether a vector field generates a probability path.

## Appendix. B: Continuity equation

<callout icon="💡" color="gray_bg">
$\text{<br />Def. (Continuous equation})$

$\text{}$It is a partial differential equation(PDE) providing a necessary and sufficient condition to ensuing that a vector field $v_t$ generates $p_t$.

$$
\frac{d}{dt}p_t(x)+\text{div}(p_t(x)v_t(x))=0 \tag{26}
$$

where $\text{div}=\sum_{i=1}^d \frac{\partial}{\partial x^i}$.
</callout>

Satisfying the continuity equation means that the change of the probability distribution coincides with the change by the vector field. Therefore, we can say that the vector field generates the probability path. Thus we can test without calculating flow function $\phi_t$.

## Appendix. C: How to compute $p_1$

Given $x_1 \in \mathbb{R}^d$.

$$
\text{Goal: }p_1(x_1)
$$

### ODE for computing $p_1(x_1)$

$$
\frac{d}{dt}\log p_t(\phi_t(x))+\text{div}(v_t(\phi_t(x))=0
$$

<toggle>
Proof

Use continuity equation with (1).

From continuity equation $\frac{\partial p_t(x)}{\partial t}+\text{div}(p_t(x)v_t(x))$, apply product rule to divergence:

$$
\frac{\partial p_t(x)}{\partial t}+\nabla p_t(x) v_t(x)+p_t(x)\text{div}(v_t(x))=0 \\ \frac{1}{p_t(x)} \frac{\partial p_t(x)}{\partial t}+\frac{\nabla p_t(x)}{p_t(x)}  v_t(x)+\text{div}(v_t(x))=0 \\ \frac{\partial \log p_t(x)}{\partial t}+\nabla \log p_t(x)  v_t(x)+\text{div}(v_t(x))=0 \tag{i}
$$

Now consider flow $\phi_t(x)$ rather than $x$.

First, consider $\log p_t(\phi_t(x))$:

$$
\frac{d}{dt}\log p_t(\phi_t(x)) = \frac{\partial \log p_t}{\partial t}(\phi_t(x))+\nabla\log p_t(\phi_t(x)) \frac{d \phi_t(x)}{dt}
$$

<p>
By (1), $\frac{d \phi_t(x)}{dt}=v_t(\phi_t(x))$, 
</p>

$$
\frac{d}{dt}\log p_t(\phi_t(x)) = \frac{\partial \log p_t}{\partial t}(\phi_t(x))+\nabla\log p_t(\phi_t(x)) \cdot v_t(\phi_t(x))
$$

Therefore, apply $\phi_t(x)$ to (i):

$$
\frac{d}{dt}\log p_t(\phi_t(x))+\text{div} (v_t(\phi_t(x)))=0
$$
</toggle>

We can compute <b>change of</b> <b>probability density</b> by computing <b>divergence of vector field</b>.

Integrate $t\in[0,1]$:

$$
\log p_1(\phi_1(x))-\log p_0(\phi_0(x))=-\int_0^1 \text{div} (v_t(\phi_t(x))) dt \tag{27}
$$

Therefore, when we know vector field, we can compute both log probability and the flow trajectory by solving ODE:

$$
\frac{d}{dt} \begin{bmatrix} \phi_t(x) \\ f(t) \end{bmatrix}=\begin{bmatrix} v_t(\phi_t(x)) \\ -\text{div}(v_t(\phi_t(x))) \end{bmatrix} \tag{28}
$$

Given initial conditions:

$$
\begin{bmatrix} \phi_0(x) \\ f(0)\end{bmatrix} = \begin{bmatrix} x_0 \\ c \end{bmatrix} \tag{29}
$$

$$
x_1=\phi_1(x),\ f(1)=c+\log p_1(x_1)-\log p_0(x_0) \tag{30}
$$

Returning to our original goal: Given $x_1$, compute $p_1(x_1)$.

We need to solve (28) in reverse:

$$
\frac{d}{ds}
\begin{bmatrix}
\phi_{1-s}(x)\\
f(1-s)
\end{bmatrix}
=
\begin{bmatrix}
-v_{1-s}(\phi_{1-s}(x))\\
\operatorname{div}(v_{1-s}(\phi_{1-s}(x)))
\end{bmatrix} \tag{31}
$$

with initial conditions at $s=0$:

$$
\begin{bmatrix} \phi_1(x) \\ f(1) \end{bmatrix} = \begin{bmatrix} x_1 \\ 0 \end{bmatrix} \tag{32}
$$

<p>
So apply $f(1)=0$ to (30), we can get $f(0)=\log p_0(x_0)-\log p_1(x_1)$. 
</p>

$$
\log p_1(x_1)=\log p_0(x_0)-f(0) \tag{33}
$$

<b>Thus we can compute </b><b>$p_1(x_1)$</b><b> first solving (31) with initial conditions (32) and then compute (33).</b>

### Unbiased estimator to $p_1(x_1)$

Since divergence of vector field is expensive, we replace by <b>unbiased Hutchinson trace estimator</b>:

$$
\frac{d}{ds}
\begin{bmatrix}
\phi_{1-s}(x)\\
\tilde{f}(1-s)
\end{bmatrix}
=
\begin{bmatrix}
-v_{1-s}(\phi_{1-s}(x))\\
z^TDv_{1-s}(\phi_{1-s}(x))z
\end{bmatrix} \tag{34}
$$

where $z\in\mathbb{R}^d$ is a sample from a random variable s.t. $\mathbb{E}zz^T=I$.

Solve (34) with initial conditions (32):

$$
\begin{aligned}\mathbb{E}_z\left[\log p_0(x_0)-\tilde{f}(0)\right]&=\log p_0(x_0)-\mathbb{E}_z\left[\tilde{f}(0)-\tilde{f}(1)\right]\\&=\log p_0(x_0)-\mathbb{E}_z\left[\int_0^1 z^T Dv_{1-s}(\phi_{1-s}(x))z\,ds\right]\\&=\log p_0(x_0)-\int_0^1\mathbb{E}_z\left[z^T Dv_{1-s}(\phi_{1-s}(x))z\right]ds\\&=\log p_0(x_0)-\int_0^1\operatorname{div}(v_{1-s}(\phi_{1-s}(x)))\,ds\\&=\log p_0(x_0)-(f(0)-f(1))\\&=\log p_0(x_0)-(\log p_0(x_0)-\log p_1(x_1))\\&=\log p_1(x_1)\end{aligned}
$$

At third equality, assuming sufficient condition of Fubini’s thm, we switched order of integration.

Thus the random variable

$$
\log p_0(x_0)-\tilde{f}(0) \tag{35}
$$

is an unbiased estimator for $\log p_1(x_1)$.

In summary, to get a <b>scalable unbiased estimation</b> of $p_1(x_1)$, we first solve ODE (34) with initial conditions (32), and then get (35).

### Transformed data

<p>
Before training, we <b>transform the data</b>, denoted by $\varphi^{-1}: \mathbb{R}^d \rightarrow \mathbb{R}^d$. 
</p>

$$
\psi(x)=\varphi \circ \phi(x)
$$

is a generative model. Where $\phi:\mathbb{R}^d \rightarrow \mathbb{R}^d$ is the model we train and final model is restoring transformation by composing reverse transformation $\varphi$.

Push forward under $\psi$ is:

$$
\begin{aligned}p_1(x)&=\psi_*p_0(x)=p_0(\phi^{-1}(\varphi^{-1}(x)))\det\left[D\phi^{-1}(\varphi^{-1}(x))\right]\det\left[D\varphi^{-1}(x)\right]\\&=\left(\phi_*p_0(\varphi^{-1}(x))\right)\det\left[D\varphi^{-1}(x)\right]\end{aligned}
$$

$$
\log p_1(x)=\log\phi_*p_0(\varphi^{-1}(x))+\log\det\left[D\varphi^{-1}(x)\right]
$$

<toggle>
Example

For images $d=H \times W \times 3$ and $\phi:[-1,1]\rightarrow [0,256]$.

We need to transform $\varphi^{-1}:[0,256]\rightarrow [-1,1]$,

$$
\varphi(y)=2^7(y+1) \\ \varphi^{-1}(x)=2^{-7}x-1
$$

$$
 
\log p_1(x)=\log\phi_*p_0(\varphi^{-1}(x))-7d \log 2 \tag{36}
$$
</toggle>

### Bits-Per-Dimension(BPD) computation

$$
\text{BPD}=\mathbb{E}_{x_1}\left[ -\frac{\log_2 p_1(x_1)}{d} \right] = \mathbb{E}_{x_1}\left[ -\frac{\log p_1(x_1)}{d \log 2} \right] \tag{37}
$$

Following (36) in example of data transformation, we get:

$$
\text{BPD}=-\frac{\log \phi * p_0(\varphi^{-1}(x))}{d\log 2}+7
$$

$\log \phi * p_0(\varphi^{-1}(x))$ is approximated by the <b>unbiased estimator</b> in (35) over $\varphi^{-1}(x_1)$.

BPD is a <b>metric that measures how well a generative model has learned the data distribution</b>. The $\log_2$ is used to express the negative log-likelihood in bits. In information theory, more probable events require less information to represent(self-information). Therefore, a <b>lower</b> BPD indicates a <b>better</b> fit to the data distribution. However, a better fit to the data distribution does not necessarily imply higher image quality.

# Flow matching

For some unknown distribution $q$, let $x_1 \sim q(x_1)$.

Assume that we only access to data samples from $q(x_1)$ but <b>no access to density function</b>.

Let $p_t$ be a probability path and $p=p_0$ is a simple distribution such as standard normal distribution $p(x)=\mathcal{N}(x|0,I)$ and $p_1$ be approximately equal to $q$.

<p />

The Flow Matching objective is to match this target probability.

Given a target probability density path $p_t(x)$ and a corresponding vector field $u_t(x)$:

$$
\mathcal{L}_\text{FM}(\theta)=\mathbb{E}_{t,p_t(x)}||v_t(x)-u_t(x)||^2 \tag{5}
$$

where $\theta$ is the learnable parameters of the CNF vector field $v_t$ and $x\sim p_t(x)$.

<p />

<p>
However, it is <b>intractable</b> since there is <b>no prior knowledge</b> of $p_t$ and $u_t$. Also, we don’t have access to a <b>closed form</b> $u_t$ that generates $p_t$. 
</p>

## Constructing $p_t,\ u_t$ from conditional probability paths and vector fields

We can construct both $p_t$ and $u_t$ using probability paths and vector fields only <b>defined per sample</b>.

Given sample $x_1$, <b>conditional probability path</b> is $p_t(x|x_1)$ where $p_0(x|x_1)=p(x)$.

And $p_1(x|x_1)$ is a distribution concentrated on $x=x_1$ s.t. $p_1(x|x_1)=\mathcal{N}(x|x_1, \sigma^2I)$, sufficiently small $\sigma$.

Since $x_1\sim q(x_1)$, we can marginalize the conditional probability paths over $q(x_1)$, <b>the marginal probability path</b>:

$$
p_t(x) = \int p_t(x|x_1)q(x_1)dx_1 \tag{6}
$$

When $t=1$, the marginal probability $\bold{p_1}$ <b>approximates the data distribution</b> $\bold{q}$:

$$
p_1(x)=\int p_1(x|x_1)q(x_1)dx_1 \approx q(x) \tag{7}
$$

<toggle>
Reference: Why $p_1(x)$ approximates $q(x)$.

For $\sigma \rightarrow 0$, normal distribution converges to Dirac delta distribution:

$$
\mathcal{N}(x|x_1, \sigma^2I) \rightarrow \delta(x-x_1) \\ \text{where } \delta(x)=0\ (x\neq0) \text{ and } \int_{-\infty}^\infty \delta(x)dx=1
$$

Thus for sufficiently small $\sigma$, $p_1(x|x_1) \approx \delta(x-x_1)$.

$$
\begin{aligned} p_1(x) &= \int p_1(x|x_1)q(x_1)dx_1 \\ &\approx \int \delta(x-x_1)q(x_1)dx_1 \\ &= q(x)\end{aligned}
$$
</toggle>

In addition, we can define a <b>marginal vector field</b>:

$$
u_t(x)=\int u_t(x|x_1) \frac{p_t(x|x_1)q(x_1)}{p_t(x)}dx_1 \tag{8}
$$

where $u_t(\cdot|x_1)$ is a conditional vector field that <b>generates</b> $p_t(\cdot|x_1)$.

From (6), $\underbrace{p_t(x)}_\text{Total probability density} = \int \underbrace{p_t(x|x_1)q(x_1)}_\text{Contribution of $x_1$}dx_1$.

For each conditional vector field for $x_1$, $u_t(x|x_1)$, we weight conditional vector field by relative contribution $\frac{p_t(x|x_1)q(x_1)}{p_t(x)}$.

<callout icon="💡" color="gray_bg">
$\text{Thm. 1}$

Given $u_t(x|x_1)$ that generates conditional probability paths $p_t(x|x_1)$ for any distribution $q(x_1)$, the <b>marginal vector field </b><b>$u_t$</b><b> in (8) generates the marginal probability path </b><b>$p_t$</b><b> </b>in (6).

i.e. $u_t$ and $p_t$ satisfy the continuity equation (26).
</callout>

<toggle>
Appendix. A: Proof of theorem 1.

We need to show that $p_t$ and $u_t$ <b>satisfy the continuity equation</b>.

Continuity equation: $\frac{d}{dt}p_t(x)+\text{div}(p_t(x)v_t(x))=0$.

Assume <b>regularity condition</b> of Leibniz Rule(for exchanging integration and differentiation) for 1st and 3rd equalities.

$$
\begin{aligned} \frac{d}{dt}p_t(x) 
&= \int (\frac{d}{dt}p_t(x|x_1))q(x_1)dx_1 \\ 
& &&\downarrow\ \text{$u_t(x|x_1) $ generates $p_t(x|x_1)$}\\
&= -\int \text{div}(u_t(x|x_1)p_t(x|x_1))q(x_1)dx_1 \\
&= -\text{div}\left( \int u_t(x|x_1)p_t(x|x_1)q(x_1)dx_1 \right) \\ 
& &&\downarrow\ \text{By (8)}\\
&=-\text{div}(u_t(x)p_t(x))
\end{aligned}
$$

Thus marginal vector field $u_t$ generates marginal probability path $p_t$.
</toggle>

## Conditional flow matching

It is still intractable to compute $u_t$ since we don’t know the distribution $q$.

We propose the <b>Conditional Flow Matching(CFM)</b> objective:

$$
\mathcal{L}_{\mathrm{CFM}}(\theta)=\mathbb{E}_{t,q(x_1),p_t(x|x_1)}\left\|v_t(x)-u_t(x|x_1)\right\|^2 \tag{9}
$$

where $t\sim \mathcal{U}[0,1],\ x_1\sim q(x_1)$ and $x\sim p_t(x|x_1)$.

We can easily sample from $p_t(x|x_1)$ and compute $u_t(x|x_1)$.

<callout icon="💡" color="gray_bg">
$\text{Thm. 2}$

Assume $p_t(x)>0$ for all $x\in\mathbb{R}^d$ and $t\in[0,1]$.

Then up to a constant independent of $\theta$, $\mathcal{L}_\text{CFM}$ and $\mathcal{L}_\text{FM}$ are equal.

Hence, $\nabla_\theta \mathcal{L}_\text{FM} = \nabla_\theta \mathcal{L}_\text{CFM}$.
</callout>

<toggle>
Appendix. A: Proof of theorem 2.

To ensure existence of all integrals and allow the changing of integration order(Fubini’s thm), we assume that $q(x)$ and $p_t(x|x_1)$ are decreasing to zero at a sufficient speed as $||x|| \rightarrow \infty$ and $u_t, v_t, \nabla_\theta v_t$ are bounded.

Note that

$$
\begin{aligned}\|v_t(x)-u_t(x)\|^2&=\|v_t(x)\|^2-2\langle v_t(x),u_t(x)\rangle+\|u_t(x)\|^2\\\|v_t(x)-u_t(x|x_1)\|^2&=\|v_t(x)\|^2-2\langle v_t(x),u_t(x|x_1)\rangle+\|u_t(x|x_1)\|^2\end{aligned}
$$

<p>
and 
</p>

$$
\begin{aligned}  
\mathbb{E}_{p_t(x)}||v_t(x)||^2 &= \int ||v_t(x)||^2p_t(x) dx \\
& &&\downarrow \ \text{By (6)}\\
&=\int \int||v_t(x)||^2p_t(x|x_1)q(x_1)dx_1 dx \\ 
& &&\downarrow \ \text{Fubini's thm}\\
&= \mathbb{E}_{q(x_1),p_t(x|x_1)}||v_t(x)||^2
\end{aligned}
$$

<p>
In addition, $u_t$ is independent of $\theta$. 
</p>

So we need to compare $\langle v_t(x),u_t(x)\rangle$ and $\langle v_t(x),u_t(x|x_1)\rangle$.

$$
\begin{aligned}\mathbb{E}_{p_t(x)}\langle v_t(x),u_t(x)\rangle&=\int\left\langle v_t(x),\frac{\int u_t(x|x_1)p_t(x|x_1)q(x_1)dx_1}{p_t(x)}\right\rangle p_t(x)dx\\&=\int\left\langle v_t(x),\int u_t(x|x_1)p_t(x|x_1)q(x_1)dx_1\right\rangle dx\\&=\int\langle v_t(x),u_t(x|x_1)\rangle p_t(x|x_1)q(x_1)dx_1dx\\&=\mathbb{E}_{q(x_1),p_t(x|x_1)}\langle v_t(x),u_t(x|x_1)\rangle\end{aligned}
$$
</toggle>

Therefore, optimizing CFM objective is equivalent to optimizing the FM objective. <b>We just need to design conditional probability paths and vector fields</b>, without access to either marginal probability path or the marginal vector field.

# Conditional probability paths and vector fields

As long as the initial distribution at $t=0$ matches the prior distribution and the final distribution at $t=1$ is concentrated around $t=1$, the conditional probability path and its corresponding conditional vector field can be flexibly designed.

We consider a <b>family of Gaussian conditional probability paths</b>:

$$
p_t(x|x_1)=\mathcal{N}(x|\mu_t(x_1), \sigma_t(x_1)^2I) \tag{10}
$$

We set $\mu_0(x_1)=0,\ \sigma_0(x_1)=1$, so that all conditional probability paths converge to the same standard Gaussian noise distribution at $t=0, \ p(x)=\mathcal{N}(x|0,I)$.

Also we set $\mu_1(x_1)=x_1,\ \sigma_1(x_1)=\sigma_\text{min}$, which is a concentrated Gaussian distribution at $x_1$.

<p />

There are <b>infinitely many vector fields that generate a given probability path</b>, we choose the <b>simplest vector field</b>. We consider the <b>flow</b>:

$$
\psi_t(x)=\sigma_t(x_1)x + \mu_t(x_1) \tag{11}
$$

$\psi_t(x)$ is the affine transformation.

According to (4), $\psi_t$ pushes the noise distribution $p_0(x|x_1)=p(x)$ to $p_t(x|x_1)$:

$$
[\psi_t]*p(x)=p_t(x|x_1) \tag{12}
$$

Using this flow, we can get a <b>vector field that generates conditional probability path</b>:

$$
\frac{d}{dt}\psi_t(x)= u_t(\psi_t(x)|x_1) \tag{13}
$$

Since the flow $\psi_t$ transforms $p(x_0)$ to $p_t(x|x_1)$ by (12), so $x \sim \psi_t(x_0) \leftrightarrow x \sim p_t(x|x_1)$.

Thus applying (13) to CFM objective:

$$
\mathcal{L}_\text{CFM}(\theta)=\mathbb{E}_{t,q(x_1),p(x_0)}||v_t(\psi_t(x_0))-\frac{d}{dt}\psi_t(x_0)||^2 \tag{14}
$$

By choosing $\psi_t$, the simplest affine transformation that generates the Gaussian probability path without unnecessary movements, we can compute the corresponding conditional vector field and incorporate it into the CFM objective.

<p />

We can use (13) to solve for $u_t$ <b>in closed form</b>.

<callout icon="💡" color="gray_bg">
$\text{Thm. 3}$

Let $p_t(x|x_1)$ be a Gaussian probability path as (10) and $\psi_t$ be a corresponding flow map as (11). Then the unique vector field that defines $\psi_t$ has the form:

$$
u_t(x|x_1)=\frac{\sigma_t'(x_1)}{\sigma_t(x_1)}(x-\mu_t(x_1))+\mu_t'(x_1) \tag{15}
$$

Thus <b>$u_t(x|x_1)$</b><b> generates the Gaussian path </b><b>$p_t(x|x_1)$</b>.
</callout>

<toggle>
Appendix. A: Proof of theorem 3.

Consider (1) for $u_t(x|x_1)$.

$$
\frac{d}{dt}\psi_t(x)=u_t(\psi_t(x)|x_1)
$$

Because $\psi_t$ is invertible, let $x=\psi_t^{-1}(y)$.

$$
\psi_t'(\psi_t^{-1}(y))=u_t(y|x_1) \tag{25}
$$

Note that $\psi_t^{-1}(y)=\frac{y-\mu_t(x_1)}{\sigma_t(x_1)}$ and $\psi_t'(x)=\sigma_t'(x_1)x + \mu_t'(x_1)$

$$
\therefore u_t(y|x_1)=\frac{\sigma_t'(x_1)}{\sigma_t(x_1)}(y-\mu_t(x_1))+\mu_t'(x_1)
$$
</toggle>

## Example I: Diffusion conditional VFs

### Variance Exploding(VE) path

The reversed (noise $\rightarrow$ data) VE path has the form:

$$
p_t(x)=\mathcal{N}(x|x_1, \sigma_{1-t}^2I)\tag{16}
$$

By (15), we get

$$
u_t(x|x_1)=-\frac{\sigma_{1-t}'}{\sigma_{1-t}}(x-x_1) \tag{17}
$$

### The Variance Preserving(VP) diffusion path

The reversed (noise $\rightarrow$ data) VP diffusion path has the form:

$$
p_t(x|x_1)=\mathcal{N}(x|\alpha_{1-t}x_1,(1-\alpha_{1-t}^2)I), \\ \text{where }\alpha_t=e^{-\frac{1}{2}T(t)},\ T(t)=\int_0^t\beta(s)ds \tag{18}
$$

By (15), we get

$$
u_t(x|x_1)=\frac{\alpha_{1-t}'}{1-\alpha_{1-t}^2}(\alpha_{1-t}x-x_1)=-\frac{T'(1-t)}{2}\left[\frac{e^{-T(1-t)}x-e^{-\frac{1}{2}T(1-t)}x_1}{1-e^{-T(1-t)}}\right] \tag{19}
$$

These VFs coincide with the vector field used in the deterministic probability flow in [Score-Based Generative Modeling through Stochastic Differential Equations](https://arxiv.org/abs/2011.13456)(Appendix. D). Even combining diffusion conditional VF with CFM objective is more robust and stable.

<toggle>
Appendix. D: Diffusion conditional vector fields

We derive the vector field governing the probability flow ODE(equation 13 in [Song et al.](https://arxiv.org/abs/2011.13456)) and compare with (16) and (19).

Note) Equation 13 in song et al.

$$
d\mathbf{x}=\left[\mathbf{f}(\mathbf{x},t)-\frac{1}{2}g(t)^2\nabla_{\mathbf{x}}\log p_t(\mathbf{x})\right]dt
$$

<image source="notion-file-block://42e0ad69-a5f8-8061-9034-d6b4f1558543/52e3bcce-01f4-4c9e-8f70-784e3419d0ad?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />

We should translate the diffusion VFs to out convention of $t=0$ at noise and $t=1$ at data.

<callout icon="💡" color="gray_bg">
$\text{Lemma. 1}$

Consider a flow defined by $u_t(x)$ generating $p_t(x)$.

<p>
Then $\tilde{u}_t(x)=-u_{1-t}(x)$ generates $\tilde{p}_t(x)=p_{1-t}(x)$ when initiated from $\tilde{p}_0(x)=p_1(x)$. 
</p>
</callout>

<toggle>
Proof

Use continuity equation (26).

$$
\begin{aligned}\frac{d}{dt}\tilde{p}_t(x)=\frac{d}{dt}p_{1-t}(x)&=-p'_{1-t}(x)\\&=\operatorname{div}(p_{1-t}(x)u_{1-t}(x))\\&=-\operatorname{div}(\tilde{p}_t(x)(-u_{1-t}(x)))\end{aligned}
$$

Therefore, $\tilde{u}_t(x)$ generates $\tilde{p}_t(x)$.
</toggle>

By this lemma, we can translate diffusion probability path.

<p />

- <b>Conditional VFs for Fokker-Planck probability paths</b>

<b>Diffusion process is defined</b> as a <b>Stochastic Differential Equation(SDE)</b>:

$$
dy=f_t dt+g_t dw \tag{38}
$$

where drift $f_t$, diffusion coefficient $g_t$, and Wiener process $dw$.

The <b>solution </b><b>$y_t$</b><b> of SDE</b> is a <b>stochastic process</b>. In other words, it is a continuous time-dependent random variable, whose probability density $p_t(y_t)$ is described by the <b>Fokker-Planck equation</b>:

$$
\frac{dp_t}{dt}=-\operatorname{div}(f_t p_t)+\frac{g_t^2}{2}\Delta p_t\tag{39}
$$

where $\Delta=\text{div}\nabla$ is the Laplace operator.

We can rewrite this equation in the form of the continuity equation.

$$
\begin{aligned}
\frac{dp_t}{dt}
&=-\operatorname{div}\left(f_t p_t-\frac{g^2}{2}\frac{\nabla p_t}{p_t}p_t\right)\\
&=-\operatorname{div}\left(\left(f_t-\frac{g_t^2}{2}\nabla\log p_t\right)p_t\right)
\\&=-\operatorname{div}(w_t p_t)
\end{aligned} \tag{40}
$$

where $w_t=f_t-\frac{g_t^2}{2}\nabla \log p_t$. This is equivalent to equation 13 in [Song et al](https://arxiv.org/abs/2011.13456).

<p />

- <b>VE path</b>

The SDE for the VE path is $dy=\sqrt{\frac{d}{dt}\sigma_t^2}dw$ where $\sigma_0=0$ and increasing to infinity as $t\rightarrow 1$.Thus $p_t(y|y_0)=\mathcal{N}(y|y_0, \sigma_t^2I)$.

The conditional VF as (40) is $w_t(y|y_0)=\frac{\sigma_t'}{\sigma_t}(y-y_0)$.

By lemma 1, $\tilde{p}_t(y|y_0)=\mathcal{N}(y|y_0,\sigma_{1-t}^2I)$ is generated by $\tilde{w}_t(y|y_0)=-\frac{\sigma_{1-t}'}{\sigma_{1-t}}(y-y_0)$.

This is equal to (17).

<p />

- <b>VP path</b>

The SDE of the VP path is $dy=-\frac{T'(t)}{2}y+\sqrt{T'(t)}dw$ where $T(t)=\int_0^t \beta(s)ds$.

And $p_t(y|y_0)=\mathcal{N}\left(y\mid e^{-\frac{1}{2}T(t)}y_0,(1-e^{-T(t)})I\right)$.

Applying to (40), we get the conditional VF.

$$
w_t(y|y_0)=\frac{T'(t)}{2}\left(\frac{y-e^{-\frac{1}{2}T(t)}y_0}{1-e^{-T(t)}}-y\right)\tag{41}
$$

Using lemma 1, we get the conditional VF for reverse probability path.

$$
\begin{aligned}\tilde{w}_t(y|y_0)&=-\frac{T'(1-t)}{2}\left(\frac{y-e^{-\frac{1}{2}T(1-t)}y_0}{1-e^{-T(1-t)}}-y\right)\\&=-\frac{T'(1-t)}{2}\left[\frac{e^{-T(1-t)}y-e^{-\frac{1}{2}T(1-t)}y_0}{1-e^{-T(1-t)}}\right]\end{aligned}
$$

This is equal to (19).
</toggle>

However, we cannot get true noise distribution such as standard normal distribution in finite time. This is because $p_t(y|y_0)=\mathcal{N}\left(y\mid e^{-\frac{1}{2}T(t)}y_0,(1-e^{-T(t)})I\right)$ in VP path and $e^{-\frac{1}{2}T(t)}>0$, so it cannot be $0$ in finite time. In next example, we can full control over the probability path.

## Example II: Optimal transport conditional VFs

Define the mean and std of probability path to simply change linearly in time.

$$
\mu_t(x)=tx_1,\ \sigma_t(x)=1-(1-\sigma_\text{min})t \tag{20}
$$

By thm 3, this path is generated by the VF:

$$
u_t(x|x_1)=\frac{x_1-(1-\sigma_\text{min})x}{1-(1-\sigma_\text{min})t} \tag{21}
$$

The conditional flow corresponding to $u_t(x|x_1)$ is:

$$
\psi_t(x)=(1-(1-\sigma_\text{min})t)x+tx_1 \tag{22}
$$

Finally, the CFM loss is:

$$
\mathcal{L}_{\mathrm{CFM}}(\theta)=\mathbb{E}_{t,q(x_1),p(x_0)}\left\|v_t(\psi_t(x_0))-\left(x_1-(1-\sigma_{\min})x_0\right)\right\|^2 \tag{23}
$$

In fact, the conditional flow $\psi_t(x)$ is the <b>Optimal Transport(OT) displacement map</b> between the two Gaussians $p_0(x|x_1)$ and $p_1(x|x_1)$.

Thus the <b>OT interpolant</b> probability path is defined as:

$$
p_t=[(1-t)\text{id}+t\psi]*p_0 \tag{24}
$$

<image source="notion-file-block://42e0ad69-a5f8-80af-89fc-f3d699bd859f/1a6788c8-a761-48e9-8cbc-56b95cb1cf49?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />

Since $\frac{d}{dt}\psi_t$ is time-independent, particles under OT displacement map move in straight line and with constant speed.

<image source="notion-file-block://42e0ad69-a5f8-8070-be39-ee72b17ed793/732647ea-f2b1-4878-8229-2a9425001c5c?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />

# Experiments

## Density modeling and sample quality

We compare [<b>DDPM</b>](/p/3df0ad69a5f881439a72fceeea290aef?v=59d0ad69a5f883b0862508d57fc1e503&pvs=25), <b>Score Matching(SM)</b>, and <b>Score Flow(SF)</b> with the <b>same model architecture</b> U-net.

<toggle>
Appendix. E.1: Diffusion baselines

- Losses

Assume (10) $p_t(x|x_1)=\mathcal{N}(x|\mu_t(x_1), \sigma_t^2(x_1)I)$.

$$
\mathcal{L}_{\mathrm{SM}}(\theta)
=\mathbb{E}_{t,q(x_1),p_t(x|x_1)}
\lambda(t)\left\|s_t(x)-\nabla\log p_t(x|x_1)\right\|^2
\tag{42}
$$

$$
=\mathbb{E}_{t,q(x_1),p_t(x|x_1)}\lambda(t)\left\|s_t(x)-\frac{x-\mu_t(x_1)}{\sigma_t^2(x_1)}\right\|^2\tag{43}
$$

If $\lambda(t)=\sigma_t^2(x_1)$, then it corresponds to the SM and $\lambda(t)=\beta(1-t)$ corresponds to SF.

<p>
The DDPM (Noise Matching) loss is 
</p>

$$
\mathcal{L}_{\mathrm{NM}}(\theta)=\mathbb{E}_{t,q(x_1),p_t(x|x_1)}\left\|\epsilon_t(x)-\frac{x-\mu_t(x_1)}{\sigma_t(x_1)}\right\|^2\tag{44}
$$

$$
=\mathbb{E}_{t,q(x_1),p_0(x_0)}\left\|\epsilon_t(\sigma_t(x_1)x_0+\mu_t(x_1))-x_0\right\|^2\tag{45}
$$

where $p_0(x)=\mathcal{N}(x|0,I)$.

<p />

- Diffusion path

We use standard VP diffusion (19).

<p />

- Sampling

Score matching samples are produced by solving ODE:

$$
u_t(x)=-\frac{T'(1-t)}{2}[s_t(x)-x] \tag{46}
$$

DDPM samples are produced by (46) setting $s_t(x)=\epsilon_t(x)/\sigma_t,\ \sigma_t=\sqrt{1-\alpha_{1-t}^2}$.
</toggle>

<image source="notion-file-block://42e0ad69-a5f8-806e-9bf8-ffd79a7a6b82/fd8a917e-7b11-4776-8b0a-a428375838b9?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />

We can see that our model produces best performance. However note that the original experimental results reported in ablation models showed much lower FID scores on CIFAR-10. This is due to our architecture not being sufficiently optimized for CIFAR-10.

<columns>
<column ratio="62.5">
<image source="notion-file-block://42e0ad69-a5f8-80a2-9280-f21547544522/efa4bf14-8883-403b-bbec-9bfe33eb688f?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />
</column>
<column ratio="37.5">
<image source="notion-file-block://42e0ad69-a5f8-8000-a13c-c363cb0a00f4/65ba82d3-1d92-4d2e-9d2c-164898215c4b?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />
</column>
</columns>

Existing models need a very high iterations, but FM generally <b>converges much faster</b>.

<image source="notion-file-block://42e0ad69-a5f8-804e-967f-f725c29cb5cd/077327df-fcd3-46b9-9b24-bcca265c016b?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />

In addition, the cost of sampling from score matching model, but <b>FM sampling cost stays constant</b>.

## Sampling efficiency

For sampling, we first sample $x_0\sim\mathcal{N}(0,I)$ and compute $\phi_1(x_0)$ by (1) with trained $v_t$ using ODE solver. Diffusion models can be sampled by SDE, but this is very inefficient, so we use ODE perspective(Appendix. D). We find that FM with OT is <b>more efficient regardless of ODE solver</b>.

<image source="notion-file-block://42e0ad69-a5f8-800e-81e3-f781fe671f9b/088b6807-25f0-4d58-9e40-ffd2a95169a6?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />

<image source="notion-file-block://42e0ad69-a5f8-803e-8c18-ca72b1896fdc/c9879bf1-e7af-41a3-b184-83fec631d869?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />

We can see that FM with OT generates images much faster.

<image source="notion-file-block://42e0ad69-a5f8-808a-9872-f8a0d0de43a6/8b32a9c9-3f64-43d7-a460-cc1aeb0c43af?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />

In the left of figure 7, we compare the per-pixel error between low NFE with 1000 NFE solutions.

NFE is the number of function evaluations, in this case, it means the number of evaluating VFs.

We can see the low cost sampling effects visualization in figure 4 right.

## Conditional sampling from low-resolution images

We experiment the <b>conditional image generation</b> such as up-scaling.

<image source="notion-file-block://42e0ad69-a5f8-80e0-9457-dcd625b10681/b571d563-33c1-44a9-b403-460faa5acfc1?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />

For PSNR and SSIM, which measure pixel-level and structural similarity, FM with OT have lower performance than regression. However, the quality of images is better.

<p />