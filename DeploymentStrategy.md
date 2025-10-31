# Deployment Strategy

## Questions for Clarification

When thinking about deployment strategies, it's important to dive deeply into how the customer plans to actually interact with the software, what kind of load the application will be under and where they'll be accessing it from.  In a real world scenario here are just a couple of things I would want to understand first.  In this kind of customer facing work, understanding the goal and needs of the custom is critical:
1.  __What is the scale of this ad agency?__  Is it a small office with 2 - 3 people using this software daily once or twice?  Is it a large, multinational agency with thousands of employees?  This could impact: Scaling, redundancy, networking requirements, etc.
2. __What is the budget for this software?__  This could impact: Compute restrictions, availability, usage limits, etc.
3.  __What is the latency requirement?__  Do we need transcripts instantly?  Can this happen in batch overnight?  This could impact: Deployment topology, local models vs. API calls, availability of the system.  

## Simple AWS Strategy - Fargate + ECS

Given this is an ad agency and not an engineering-heavy organization, a simple managed solution likely works best. The AWS requirement narrows down the tool options. An ECS Fargate Task is a good candidate and could easily be coupled with other AWS services like S3. You could see a workflow where a transcript is loaded to S3, a new file upload event triggers invoking our software with the new file, and the processed result is deposited back in S3.

## Cost

There are several things that influence cost that are unknown here. A couple are:
1.  __Availability, usage, and latency__: The faster we need responses, the more compute required, and the more load the software is under increases the total cost. This should be fine-tuned to the use case.
2.  __External Services__: External models via an API on a per-usage basis will cost less with lower usage patterns (a couple of invocations a day). If usage is going to be much higher (several thousand invocations per day), a self-hosted model should be considered. We mocked the fact checking service, but in the real world an external service would have the same issue. There would be a similar shift in cost savings from a 3rd party service to a self-hosted system like a RAG pipeline that would happen the more usage the service gets.

## Scalability

Using the ECS Fargate approach gives us lots of flexibility with scaling. Scaling happens horizontally with redundancy, and not with compute. Compute requirements depend on how much processing will happen on the instance and our budget ceiling.

## Fault tolerance

AWS ECS Fargate applications can be easily configured to spin up new instances if problems occur. This is done through monitoring things like latency, CPU usage, and memory usage.

## Other 

Other things that should be considered in a final deployment strategy:
1.  __Infrastructure as Code__: This makes deployment standardized, clear, and repeatable.
2.  __CI/CD__: Standardized automated deployment with guardrails using tests.
3.  __Monitoring__: Tools like Grafana and Prometheus integrate well with AWS services like CloudWatch to allow monitoring of system health and alerting to know when things go wrong immediately. It helps to identify and solve problems before the customer knows they happened.