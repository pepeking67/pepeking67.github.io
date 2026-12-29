이 논문은 기존의 DRL에서 발생하는 학습 초기 수집한 experience에 과적합되어 이후 수집한 데이터를 활용하지 못하는 문제(primacy bias)를 해결하고자 한다. 이 논문은 off-policy 알고리즘에서 replay buffer에 의해 이런 primacy bias가 발생한다고 주장한다. Replay buffer를 사용할 때 초기에는 데이터가 적어 buffer의 데이터들이 더 많이 학습될 가능성이 높기 때문에 이런 초기 데이터들에 과적합되는 문제가 발생한다. Replay buffer의 크기를 단순히 키워도 이후 여러 step을 거치면서 학습을 진행하는 데 이 때 여전히 초기 데이터에 과적합되어 학습이 편향되는 문제가 있다.

<p>
이를 해결하기 위해 일부 neural network의 일부 layer의 parameter를 주기적으로 초기화한다. 해당 논문에서는 마지막 layer를 초기화한다. 
</p>

<image source="notion-file-block://4450ad69-a5f8-80a4-a880-efa9bdca78d3/8b0544c1-ebf7-498e-be5a-d63aaa6a1453?space_id=a572f2a2-f7b0-4923-b5c0-74f5db67bcd1&name=image.png" />

SAC의 경우 network 전체를 초기화하는데 실험적으로 네트워크를 전부 초기화해도 replay buffer가 유지되기 때문에 빠르게 성능을 회복할 수 있는 것을 확인했다. 이를 통해 단순히 off-policy RL의 경우 네트워크 파라미터만 고려하는 것이 아니라 replay buffer의 품질을 고려해야 함을 알 수 있다. 최대한 좋은 경험을 쌓아서 이를 통해 처음부터 다시 학습하면 더 좋은 성능을 얻을 수 있다.

<p />
