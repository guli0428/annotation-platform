import os
import sys
import csv
import hashlib
import random
import requests
import uuid


MOVIES = [
    {'id': '1292052', 'name': '肖申克的救赎'},
    {'id': '1291546', 'name': '霸王别姬'},
    {'id': '1295644', 'name': '阿甘正传'},
    {'id': '26683290', 'name': '盗梦空间'},
    {'id': '27010768', 'name': '星际穿越'},
    {'id': '27590735', 'name': '千与千寻'},
    {'id': '27605698', 'name': '泰坦尼克号'},
    {'id': '30163509', 'name': '我不是药神'},
    {'id': '30253814', 'name': '流浪地球'},
    {'id': '30393559', 'name': '哪吒之魔童降世'},
    {'id': '33456735', 'name': '你好李焕英'},
    {'id': '34178735', 'name': '长津湖'},
    {'id': '35414158', 'name': '独行月球'},
    {'id': '35561387', 'name': '满江红'},
    {'id': '35668728', 'name': '消失的她'},
]

USER_PREFIXES = [
    '影评达人', '电影爱好者', '文艺青年', '资深影迷', '路人甲',
    '专业影评', '小白观众', '电影发烧友', '追剧狂魔', '深夜看片',
    '周末影院', '爆米花达人', '剧情控', '演技粉', '画面党',
    '音乐爱好者', '台词控', '细节控', '二刷党', '冷门片挖掘者',
]

POSITIVE_TEMPLATES = [
    '这部电影真的太棒了，强烈推荐！',
    '剧情紧凑，演员演技在线，值得一看！',
    '画面精美，音乐动人，是一部佳作。',
    '看完久久不能平静，太感人了。',
    '超出预期的好片，五星好评！',
    '导演功力深厚，每一个镜头都很用心。',
    '剧本扎实，逻辑清晰，没有漏洞。',
    '演员们的表演非常出色，代入感很强。',
    '配乐非常加分，完美烘托了剧情氛围。',
    '这是今年看过最好的电影之一！',
    '故事很有深度，值得细细品味。',
    '节奏把控得很好，全程无尿点。',
    '情感真挚，让人感同身受。',
    '视觉效果震撼，制作精良。',
    '角色塑造立体，人物鲜明。',
]

NEGATIVE_TEMPLATES = [
    '剧情有点拖沓，节奏不够紧凑。',
    '结局让人失望，前面铺垫太多。',
    '演员表演略显生硬，不够自然。',
    '特效一般，没有达到预期效果。',
    '故事线不够清晰，有些混乱。',
    '整体感觉一般，可能不会二刷。',
    '有些情节不太合理，需要改进。',
    '时长太长，中间有些无聊。',
    '和预告片相比差距有点大。',
    '期待太高，实际有点失望。',
    '剪辑混乱，影响观看体验。',
    '配乐不合适，破坏了氛围。',
    '人物动机不明，难以理解。',
    '逻辑漏洞太多，难以接受。',
    '叙事平淡，缺乏亮点。',
]

MIXED_TEMPLATES = [
    '整体还不错，有些地方可以改进。',
    '前半段很好看，后半段略显乏力。',
    '演员表现不错，剧情有待加强。',
    '值得一看，但不要抱太高期望。',
    '有亮点也有不足，总体还行。',
    '画面很美，故事一般。',
    '音乐很棒，剧情稍显平淡。',
    '部分情节很精彩，整体中规中矩。',
    '适合喜欢这类题材的观众。',
    '可以一看，但不必特意去电影院。',
    '优缺点都很明显，看个人喜好。',
    '前半段惊艳，后半段平庸。',
    '演员阵容强大，但剧本一般。',
    '创意不错，执行有待提高。',
    '值得支持，但有进步空间。',
]

RATINGS = ['五星', '四星', '三星', '二星', '一星']
TAGS = ['剧情', '爱情', '科幻', '悬疑', '喜剧', '动作', '动画', '战争', '文艺', '犯罪']


def generate_comment(movie, index):
    comment_type = random.choice(['positive', 'negative', 'mixed'])
    
    if comment_type == 'positive':
        base_content = random.choice(POSITIVE_TEMPLATES)
    elif comment_type == 'negative':
        base_content = random.choice(NEGATIVE_TEMPLATES)
    else:
        base_content = random.choice(MIXED_TEMPLATES)
    
    rating = random.choice(RATINGS)
    tag = random.choice(TAGS)
    rand_str = str(uuid.uuid4())[:8]
    
    content = f"{movie['name']}：{base_content} 评分：{rating}，标签：{tag}，ID：{rand_str}"
    
    title = f"{random.choice(USER_PREFIXES)}_{index}_{rand_str[:4]}"
    
    return {
        'title': title,
        'content': content,
        'source_url': f'https://movie.douban.com/subject/{movie["id"]}/',
        'published_at': f'{random.randint(2023, 2026)}-{str(random.randint(1, 12)).zfill(2)}-{str(random.randint(1, 28)).zfill(2)}',
    }


def generate_data(count=1000):
    comments = []
    for i in range(count):
        movie = random.choice(MOVIES)
        comment = generate_comment(movie, i)
        comments.append(comment)
        if (i + 1) % 3000 == 0:
            print(f'Generated {i + 1}/{count} comments...')
    return comments


def save_to_csv(comments, filename):
    output_dir = os.path.dirname(filename)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    fieldnames = ['title', 'content', 'source_url', 'published_at', 'hash']
    
    with open(filename, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        
        for comment in comments:
            combined = f"{comment['title']}{comment['content']}"
            comment['hash'] = hashlib.md5(combined.encode('utf-8')).hexdigest()
            writer.writerow(comment)
    
    print(f'\n[INFO] Saved {len(comments)} comments to {filename}')


def import_to_database(file_path):
    api_url = 'http://localhost:5000/api/data/import'
    login_url = 'http://localhost:5000/api/auth/login'
    
    try:
        print('\n[INFO] Logging in to backend...')
        login_response = requests.post(
            login_url,
            json={'username': 'admin', 'password': '123456'}
        )
        login_response.raise_for_status()
        token = login_response.json()['access_token']
        
        print('[INFO] Importing data to database...')
        with open(file_path, 'rb') as f:
            files = {'file': f}
            headers = {'Authorization': f'Bearer {token}'}
            response = requests.post(api_url, files=files, headers=headers)
            
        if response.status_code == 200:
            data = response.json()
            print(f'[SUCCESS] Data imported successfully. Total: {data.get("inserted_count", 0)}, Skipped: {data.get("skipped_count", 0)}')
            return True
        else:
            print(f'[ERROR] Import failed: {response.text}')
            return False
            
    except Exception as e:
        print(f'[ERROR] Import error: {e}')
        return False


def main():
    print('=' * 60)
    print('  Data Generator & Import Tool')
    print('=' * 60)
    
    count = 18000
    print(f'\n[INFO] Generating {count} movie comments...')
    
    comments = generate_data(count)
    print(f'[INFO] Generated {len(comments)} comments')
    
    output_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'douban_reviews.csv')
    save_to_csv(comments, output_file)
    
    print('\n[INFO] Importing data to database...')
    if import_to_database(output_file):
        print('\n' + '=' * 60)
        print('  All tasks completed successfully!')
        print('=' * 60)
    else:
        print('\n[ERROR] Failed to import data')
        sys.exit(1)


if __name__ == '__main__':
    main()
