# Hadoop MapReduce, Hive & Pig Analytics

These scripts work both on a real **Apache Hadoop / HDFS / YARN** cluster (via Hadoop Streaming) AND locally through our zero-cluster streaming simulator (`python -m youtube_ip_agent.cli hadoop`), which executes the exact `mapper -> shuffle/sort -> reducer` subprocess pipeline and verifies numeric parity against SQL!

## Real HDFS / Hadoop Streaming Commands

```bash
# 1. Stage dataset into HDFS partitioned directory
hdfs dfs -mkdir -p /user/youtube_ip/raw /user/youtube_ip/output
hdfs dfs -put data/sample/youtube_trending_benchmark.csv /user/youtube_ip/raw/

# 2. Job 1: Category Views, Engagement & Count Aggregation
hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-*.jar \
  -files hadoop/mapper_category_stats.py,hadoop/reducer_category_stats.py \
  -mapper "python3 mapper_category_stats.py" \
  -reducer "python3 reducer_category_stats.py" \
  -input /user/youtube_ip/raw/youtube_trending_benchmark.csv \
  -output /user/youtube_ip/output/category_stats

# 3. Job 2: Distributed Tag Frequency & Average Reach
hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-*.jar \
  -files hadoop/mapper_tag_tfidf.py,hadoop/reducer_tag_tfidf.py \
  -mapper "python3 mapper_tag_tfidf.py" \
  -reducer "python3 reducer_tag_tfidf.py" \
  -input /user/youtube_ip/raw/youtube_trending_benchmark.csv \
  -output /user/youtube_ip/output/tag_stats

# 4. Job 3: Region x Dislike/Sentiment Risk Distribution
hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-*.jar \
  -files hadoop/mapper_sentiment_region.py,hadoop/reducer_sentiment_region.py \
  -mapper "python3 mapper_sentiment_region.py" \
  -reducer "python3 reducer_sentiment_region.py" \
  -input /user/youtube_ip/raw/youtube_trending_benchmark.csv \
  -output /user/youtube_ip/output/sentiment_region
```

## Hive & Pig
- Run Hive HQL: `hive -f hadoop/hive_queries.hql`
- Run Apache Pig: `pig -f hadoop/pig_analytics.pig`
