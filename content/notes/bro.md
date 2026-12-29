<p>
기존 논문들의 경우 알고리즘을 개선하여 sample efficiency를 향상시켰다. 이 논문에서는 model scaling을 통해서 sample efficiency를 높이고자 한다. 기존 연구에서는 discrete action space에서 model scaling을 통해 sample efficiency를 향상시켰는데, 이 논문에서는 continuous action space에서도 model scaling을 효과적으로 적용할 방법을 연구한다. 
</p>

<p>
Continuous action space의 경우 기존에 상대적으로 작은 네트워크를 사용했었다. 첫 번째로, 주로 continuous action space를 가지는 환경의 state의 경우 보통 작기 때문에, 예를 들어 로봇, 작은 MLP로도 충분히 표현력을 확보할 수 있다고 생각했다. 그리고 RL에서는 데이터 수집 비용이 크기 때문에 큰 네트워크를 충분히 학습시키기 어려웠다. 게다가 actor-critic 알고리즘의 경우 상호작용하면서 gradient update를 반복하는데 네트워크가 커지면 계산 비용도 증가한다. 또한 부트스트래핑에 의한 오차 누적 전파와 primacy bias 문제도 큰 네트워크의 경우 초기 데이터에 과적합하기 쉽기 때문에 학습 안정성이 떨어지는 문제가 있다. 따라서 기존 연구에서는 continuous DRL의 경우 상대적으로 작은 네트워크를 사용하고, 알고리즘 자체를 개선해서 sample efficiency를 높이고자 하였다. 
</p>

<p>
해당 논문에서는 두 가지 scaling 방식에 집중한다. 첫 번째로, parameter scaling의 경우 신경망의 파라미터를 늘려 model capacity를 향상시키는 방법이다. 이 논문에서는 critic network를 scaling한다. 두 번째로, replay ratio scaling이다. Replay ratio는 환경 step 수에 따른 gradient update 비율이다. 이전 논문에서도 봤듯이 너무 이 값이 크면 primacy bias가 커진다. 해당 논문에서는 적절한 regularization이 적용되면, critic parameter scaling이 효과적으로 성능을 향상시킬 수 있음을 발견했다. 
</p>

<p>
효과적인 scaling을 가능하게 하는 요소를 찾기 위해 batch size, distributional Q-values, NN regularization, optimistic exploration, critic network capacity, replay ratio들을 실험적으로 분석했다. 이를 기반으로 BRO 알고리즘을 설계한다. Bigger Regularized Optimistic으로 더 큰 critic network와 강한 regularization을 결합한다. Optimistic exploration의 경우 아직 충분히 경험하지 않은 행동에 높은 가치를 부여하는 탐색 방식이다. Regularization으로는 layer normalization, weight decay, full parameter reset을 사용했다. 기존 TD3와 SAC와 같은 논문은 과적합을 방지하기 위해 clipped double Q-learning을 사용하였다. 하지만 이는 underestimation을 유발할 수 있고, BRO에서는 강한 regularization을 통해 과적합을 충분히 완화할 수 있다고 판단했기 때문에 단순히 두 critic의 평균을 사용한다. Optimistic exploration은 critic의 좋은 표현력을 사용하기 위해 다양한 데이터를 수집하기 위해 사용된다. 
</p>

<p>
실험을 통해 기존 RL의 알고리즘 기법들을 critic scaling으로 많은 부분을 대체할 수 있었음을 확인할 수 있었다. 이를 통해 충분한 표현력을 갖춘 critic을 적절하게 학습하는 것만으로도 sample efficiency를 높일 수 있었음을 실험적으로 검증하였다. 
</p>

<image source="notion-file-block://4450ad69-a5f8-80f0-931a-ec2415d295e1/a0a183b2-bf3a-4f3d-846c-d48803a638b8?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />

<image source="notion-file-block://4450ad69-a5f8-8088-9975-c16f483d3cb5/c6d20723-7e60-439a-9160-d008d9d28a8a?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />

<p />
