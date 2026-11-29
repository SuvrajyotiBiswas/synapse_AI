---
tags:
- sentence-transformers
- sentence-similarity
- feature-extraction
- dense
- generated_from_trainer
- dataset_size:421
- loss:CosineSimilarityLoss
base_model: sentence-transformers/all-MiniLM-L6-v2
widget:
- source_sentence: 'Harvest water in dry coastal climates in remote monitoring — case
    004586 Synthetic scenario 004586: Harvest water. Context: remote monitoring. Objective:
    lower maintenance. Constraint: limited budget. water|collection requires_real_world_investigation
    lower maintenance'
  sentences:
  - Compliant mechanisms — water systems / safety-focused Illustrative adaptation
    of Elastic deformation provides motion with fewer joints for water systems; proposed
    under intermittent power. Not experimentally validated. flexibility|modularity|motion
    Fatigue and material strain limits
  - Controlled release dosing — education facilities / modular Illustrative adaptation
    of A carrier meters an active agent over time for education facilities; proposed
    under limited budget. Not experimentally validated. delivery|timing|efficiency
    Dose variability and biocompatibility
  - Thermal mass buffering — distributed networks / low-cost Illustrative adaptation
    of High heat capacity delays indoor temperature changes for distributed networks;
    proposed under restricted installation space. Not experimentally validated. thermal|storage|buffering
    Slow response; climate dependent
- source_sentence: 'Reduce vibration in rotating machines in disaster response — case
    013970 Synthetic scenario 013970: Reduce vibration. Context: disaster response.
    Objective: increase resilience. Constraint: variable climate. vibration|damping
    requires_real_world_investigation increase resilience'
  sentences:
  - Tuned mass damping — disaster response / climate-adaptive Illustrative adaptation
    of Secondary oscillators absorb energy near a targeted vibration frequency for
    disaster response; proposed under limited budget. Not experimentally validated.
    vibration|damping|resilience Limited bandwidth and tuning sensitivity
  - Adaptive traffic signaling — water systems / low-cost Illustrative adaptation
    of Signal phases respond to measured traffic demand for water systems; proposed
    under low connectivity. Not experimentally validated. feedback|allocation|routing
    Sensor quality and network spillback
  - Triage prioritization — circular economy / high-load Illustrative adaptation of
    Urgent cases receive priority based on assessed need for circular economy; proposed
    under intermittent power. Not experimentally validated. allocation|prioritization|safety
    Risk of bias and misclassification
- source_sentence: 'Harvest water in dry coastal climates in remote monitoring — case
    015786 Synthetic scenario 015786: Harvest water. Context: remote monitoring. Objective:
    minimize material waste. Constraint: variable climate. water|collection requires_real_world_investigation
    minimize material waste'
  sentences:
  - Thermal energy storage — disaster response / modular Illustrative adaptation of
    Heat or cold is stored for use at a different time for disaster response; proposed
    under low connectivity. Not experimentally validated. thermal|storage|peak reduction
    Losses and insulation needs
  - Thermal energy storage — smart manufacturing / low-cost Illustrative adaptation
    of Heat or cold is stored for use at a different time for smart manufacturing;
    proposed under limited budget. Not experimentally validated. thermal|storage|peak
    reduction Losses and insulation needs
  - Tuned mass damping — circular economy / high-load Illustrative adaptation of Secondary
    oscillators absorb energy near a targeted vibration frequency for circular economy;
    proposed under limited skilled labor. Not experimentally validated. vibration|damping|resilience
    Limited bandwidth and tuning sensitivity
- source_sentence: 'Harvest water in dry coastal climates in transport networks —
    case 048266 Synthetic scenario 048266: Harvest water. Context: transport networks.
    Objective: improve monitoring. Constraint: limited skilled labor. water|collection
    requires_real_world_investigation improve monitoring'
  sentences:
  - Biochar adsorption — circular economy / resource-constrained Illustrative adaptation
    of Porous carbon-rich solids retain some dissolved contaminants for circular economy;
    proposed under low connectivity. Not experimentally validated. filtration|surface|adsorption
    Capacity is finite; contaminant-specific
  - Vehicle platooning — agricultural systems / baseline Illustrative adaptation of
    Coordinated spacing can reduce aerodynamic drag and smooth motion for agricultural
    systems; proposed under limited budget. Not experimentally validated. coordination|efficiency|motion
    Communication and safety constraints
  - Crop rotation diversity — renewable energy / rapid-deployment Illustrative adaptation
    of Alternating crop families changes pest pressure and nutrient demands for renewable
    energy; proposed under limited budget. Not experimentally validated. diversity|resilience|soil
    Requires multi-season planning
- source_sentence: 'Reduce vibration in rotating machines in remote monitoring — case
    043770 Synthetic scenario 043770: Reduce vibration. Context: remote monitoring.
    Objective: enhance scalability. Constraint: limited skilled labor. vibration|damping
    requires_real_world_investigation enhance scalability'
  sentences:
  - Biochar adsorption — water systems / energy-efficient Illustrative adaptation
    of Porous carbon-rich solids retain some dissolved contaminants for water systems;
    proposed under low connectivity. Not experimentally validated. filtration|surface|adsorption
    Capacity is finite; contaminant-specific
  - Thermal mass buffering — water systems / low-maintenance Illustrative adaptation
    of High heat capacity delays indoor temperature changes for water systems; proposed
    under restricted installation space. Not experimentally validated. thermal|storage|buffering
    Slow response; climate dependent
  - Drip irrigation dosing — public healthcare / energy-efficient Illustrative adaptation
    of Water is delivered in small quantities close to roots for public healthcare;
    proposed under limited budget. Not experimentally validated. water|delivery|efficiency
    Emitter clogging and installation cost
pipeline_tag: sentence-similarity
library_name: sentence-transformers
---

# SentenceTransformer based on sentence-transformers/all-MiniLM-L6-v2

This is a [sentence-transformers](https://www.SBERT.net) model finetuned from [sentence-transformers/all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2). It maps inputs to a 384-dimensional dense vector space and can be used for semantic textual similarity, semantic search, paraphrase mining, classification, clustering, and more.

## Model Details

### Model Description
- **Model Type:** Sentence Transformer
- **Base model:** [sentence-transformers/all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) <!-- at revision 1110a243fdf4706b3f48f1d95db1a4f5529b4d41 -->
- **Maximum Sequence Length:** 256 tokens
- **Output Dimensionality:** 384 dimensions
- **Similarity Function:** Cosine Similarity
- **Supported Modality:** Text
<!-- - **Training Dataset:** Unknown -->
<!-- - **Language:** Unknown -->
<!-- - **License:** Unknown -->

### Model Sources

- **Documentation:** [Sentence Transformers Documentation](https://sbert.net)
- **Repository:** [Sentence Transformers on GitHub](https://github.com/huggingface/sentence-transformers)
- **Hugging Face:** [Sentence Transformers on Hugging Face](https://huggingface.co/models?library=sentence-transformers)

### Full Model Architecture

```
SentenceTransformer(
  (0): Transformer({'transformer_task': 'feature-extraction', 'modality_config': {'text': {'method': 'forward', 'method_output_name': 'last_hidden_state'}}, 'module_output_name': 'token_embeddings', 'architecture': 'BertModel'})
  (1): Pooling({'embedding_dimension': 384, 'pooling_mode': 'mean', 'include_prompt': True})
  (2): Normalize({'module_input_name': 'sentence_embedding', 'module_output_name': 'sentence_embedding'})
)
```

## Usage

### Direct Usage (Sentence Transformers)

First install the Sentence Transformers library:

```bash
pip install -U sentence-transformers
```
Then you can load this model and run inference.
```python
from sentence_transformers import SentenceTransformer

# Download from the 🤗 Hub
model = SentenceTransformer("sentence_transformers_model_id")
# Run inference
sentences = [
    'Reduce vibration in rotating machines in remote monitoring — case 043770 Synthetic scenario 043770: Reduce vibration. Context: remote monitoring. Objective: enhance scalability. Constraint: limited skilled labor. vibration|damping requires_real_world_investigation enhance scalability',
    'Biochar adsorption — water systems / energy-efficient Illustrative adaptation of Porous carbon-rich solids retain some dissolved contaminants for water systems; proposed under low connectivity. Not experimentally validated. filtration|surface|adsorption Capacity is finite; contaminant-specific',
    'Drip irrigation dosing — public healthcare / energy-efficient Illustrative adaptation of Water is delivered in small quantities close to roots for public healthcare; proposed under limited budget. Not experimentally validated. water|delivery|efficiency Emitter clogging and installation cost',
]
embeddings = model.encode(sentences)
print(embeddings.shape)
# [3, 384]

# Get the similarity scores for the embeddings
similarities = model.similarity(embeddings, embeddings)
print(similarities)
# tensor([[1.0000, 0.5526, 0.5252],
#         [0.5526, 1.0000, 0.6054],
#         [0.5252, 0.6054, 1.0000]])
```

<!--
### Downstream Usage (Sentence Transformers)

You can finetune this model on your own dataset.

<details><summary>Click to expand</summary>

</details>
-->

<!--
### Out-of-Scope Use

*List how the model may foreseeably be misused and address what users ought not to do with the model.*
-->

<!--
## Bias, Risks and Limitations

*What are the known or foreseeable issues stemming from this model? You could also flag here known failure cases or weaknesses of the model.*
-->

<!--
### Recommendations

*What are recommendations with respect to the foreseeable issues? For example, filtering explicit content.*
-->

## Training Details

### Training Dataset

#### Unnamed Dataset

* Size: 421 training samples
* Columns: <code>sentence_0</code>, <code>sentence_1</code>, and <code>label</code>
* Approximate statistics based on the first 100 samples:
  |          | sentence_0                                                                         | sentence_1                                                                         | label                                                          |
  |:---------|:-----------------------------------------------------------------------------------|:-----------------------------------------------------------------------------------|:---------------------------------------------------------------|
  | type     | string                                                                             | string                                                                             | float                                                          |
  | modality | text                                                                               | text                                                                               |                                                                |
  | details  | <ul><li>min: 53 tokens</li><li>mean: 61.99 tokens</li><li>max: 75 tokens</li></ul> | <ul><li>min: 49 tokens</li><li>mean: 56.84 tokens</li><li>max: 68 tokens</li></ul> | <ul><li>min: 0.0</li><li>mean: 0.62</li><li>max: 1.0</li></ul> |
* Samples:
  | sentence_0                                                                                                                                                                                                                                                                                                                                                               | sentence_1                                                                                                                                                                                                                                                                                                                                                        | label            |
  |:-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:-----------------|
  | <code>Reduce urban traffic congestion during rush hour in high-humidity environments — case 036673 Synthetic scenario 036673: Reduce urban traffic congestion during rush hour. Context: high-humidity environments. Objective: reduce downtime. Constraint: restricted installation space. routing\|allocation requires_real_world_investigation reduce downtime</code> | <code>Solar tracking — industrial automation / rapid-deployment Illustrative adaptation of Orienting collectors toward sunlight increases incident radiation for industrial automation; proposed under limited budget. Not experimentally validated. adaptation\|energy\|efficiency Moving parts and control consume energy</code>                                | <code>0.0</code> |
  | <code>Limit infection transmission within small clinics in education facilities — case 014832 Synthetic scenario 014832: Limit infection transmission within small clinics. Context: education facilities. Objective: improve accessibility. Constraint: variable climate. isolation\|containment requires_real_world_investigation improve accessibility</code>         | <code>Microgrid islanding — community infrastructure / baseline Illustrative adaptation of Local networks disconnect and operate independently during disturbances for community infrastructure; proposed under strict safety requirements. Not experimentally validated. distributed\|resilience\|isolation Protection and stability controls are complex</code> | <code>0.5</code> |
  | <code>Reduce wasted energy in industrial equipment in renewable energy — case 037892 Synthetic scenario 037892: Reduce wasted energy. Context: renewable energy. Objective: improve response time. Constraint: restricted installation space. efficiency\|feedback requires_real_world_investigation improve response time</code>                                        | <code>Ant colony stigmergy — education facilities / high-load Illustrative adaptation of Local pheromone-like signals coordinate distributed exploration without central control for education facilities; proposed under limited budget. Not experimentally validated. distributed\|routing\|coordination Feedback loops can converge on suboptimal paths</code> | <code>0.5</code> |
* Loss: [<code>CosineSimilarityLoss</code>](https://sbert.net/docs/package_reference/sentence_transformer/losses.html#cosinesimilarityloss) with these parameters:
  ```json
  {
      "loss_fct": "torch.nn.modules.loss.MSELoss",
      "cos_score_transformation": "torch.nn.modules.linear.Identity"
  }
  ```

### Training Hyperparameters
#### Non-Default Hyperparameters

- `multi_dataset_batch_sampler`: round_robin

#### All Hyperparameters
<details><summary>Click to expand</summary>

- `per_device_train_batch_size`: 8
- `num_train_epochs`: 3
- `max_steps`: -1
- `learning_rate`: 5e-05
- `lr_scheduler_type`: linear
- `lr_scheduler_kwargs`: None
- `warmup_steps`: 0
- `optim`: adamw_torch_fused
- `optim_args`: None
- `weight_decay`: 0.0
- `adam_beta1`: 0.9
- `adam_beta2`: 0.999
- `adam_epsilon`: 1e-08
- `optim_target_modules`: None
- `gradient_accumulation_steps`: 1
- `average_tokens_across_devices`: True
- `max_grad_norm`: 1
- `label_smoothing_factor`: 0.0
- `bf16`: False
- `fp16`: False
- `bf16_full_eval`: False
- `fp16_full_eval`: False
- `tf32`: None
- `activation_checkpointing`: False
- `activation_checkpointing_kwargs`: None
- `gradient_checkpointing`: False
- `gradient_checkpointing_kwargs`: None
- `torch_compile`: False
- `torch_compile_backend`: None
- `torch_compile_mode`: None
- `use_liger_kernel`: False
- `liger_kernel_config`: None
- `use_cache`: False
- `neftune_noise_alpha`: None
- `torch_empty_cache_steps`: None
- `auto_find_batch_size`: False
- `log_on_each_node`: True
- `logging_nan_inf_filter`: True
- `include_num_input_tokens_seen`: no
- `log_level`: passive
- `log_level_replica`: warning
- `disable_tqdm`: False
- `project`: huggingface
- `trackio_space_id`: None
- `trackio_bucket_id`: None
- `trackio_static_space_id`: None
- `per_device_eval_batch_size`: 8
- `prediction_loss_only`: True
- `eval_on_start`: False
- `eval_do_concat_batches`: True
- `eval_use_gather_object`: False
- `eval_accumulation_steps`: None
- `include_for_metrics`: []
- `batch_eval_metrics`: False
- `save_only_model`: False
- `save_on_each_node`: False
- `enable_jit_checkpoint`: False
- `push_to_hub`: False
- `hub_private_repo`: None
- `hub_model_id`: None
- `hub_strategy`: every_save
- `hub_always_push`: False
- `hub_revision`: None
- `load_best_model_at_end`: False
- `ignore_data_skip`: False
- `restore_callback_states_from_checkpoint`: False
- `full_determinism`: False
- `seed`: 42
- `data_seed`: None
- `use_cpu`: False
- `accelerator_config`: {'split_batches': False, 'dispatch_batches': None, 'even_batches': True, 'use_seedable_sampler': True, 'non_blocking': False, 'gradient_accumulation_kwargs': None}
- `parallelism_config`: None
- `dataloader_drop_last`: False
- `dataloader_num_workers`: 0
- `dataloader_pin_memory`: True
- `dataloader_persistent_workers`: False
- `dataloader_prefetch_factor`: None
- `dataloader_multiprocessing_context`: None
- `dataloader_in_order`: True
- `remove_unused_columns`: True
- `label_names`: None
- `train_sampling_strategy`: random
- `length_column_name`: length
- `ddp_find_unused_parameters`: None
- `ddp_bucket_cap_mb`: None
- `ddp_broadcast_buffers`: False
- `ddp_static_graph`: None
- `ddp_backend`: None
- `ddp_timeout`: 1800
- `fsdp`: None
- `fsdp_config`: None
- `deepspeed`: None
- `debug`: []
- `skip_memory_metrics`: True
- `do_predict`: False
- `resume_from_checkpoint`: None
- `local_rank`: -1
- `prompts`: None
- `batch_sampler`: batch_sampler
- `multi_dataset_batch_sampler`: round_robin
- `router_mapping`: {}
- `learning_rate_mapping`: {}
- `warmup_ratio`: None

</details>

### Training Time
- **Training**: 11.7 seconds

### Framework Versions
- Python: 3.12.10
- Sentence Transformers: 6.3.0
- Transformers: 5.23.0
- PyTorch: 2.14.1+cu126
- Accelerate: 1.15.0
- Datasets: 5.2.0
- Tokenizers: 0.23.3

## Additional Resources

- [Training and Finetuning Embedding Models with Sentence Transformers](https://huggingface.co/blog/train-sentence-transformers): the end-to-end guide for training or finetuning Sentence Transformer models.
- [Introduction to Matryoshka Embedding Models](https://huggingface.co/blog/matryoshka): variable-size embeddings that can be truncated with minimal quality loss.
- [Binary and Scalar Embedding Quantization for Significantly Faster & Cheaper Retrieval](https://huggingface.co/blog/embedding-quantization): post-training compression of embedding vectors.
- [Multimodal Embedding & Reranker Models with Sentence Transformers](https://huggingface.co/blog/multimodal-sentence-transformers): use text, image, audio, and video models through the same API.
- [Training and Finetuning Multimodal Embedding & Reranker Models with Sentence Transformers](https://huggingface.co/blog/train-multimodal-sentence-transformers): train multimodal embedding models, with a Visual Document Retrieval walkthrough.

## Citation

### BibTeX

#### Sentence Transformers
```bibtex
@inproceedings{reimers-2019-sentence-bert,
    title = "Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks",
    author = "Reimers, Nils and Gurevych, Iryna",
    booktitle = "Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing",
    month = "11",
    year = "2019",
    publisher = "Association for Computational Linguistics",
    url = "https://arxiv.org/abs/1908.10084",
}
```

<!--
## Glossary

*Clearly define terms in order to be accessible across audiences.*
-->

<!--
## Model Card Authors

*Lists the people who create the model card, providing recognition and accountability for the detailed work that goes into its construction.*
-->

<!--
## Model Card Contact

*Provides a way for people who have updates to the Model Card, suggestions, or questions, to contact the Model Card authors.*
-->