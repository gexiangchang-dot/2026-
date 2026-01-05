import random
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rnn.trainer import RNNTrainer

def generate_training_data(num_samples=1000):
    lost_items = []
    found_items = []
    labels = []
    
    categories = ['手机', '钱包', '身份证', '学生证', '银行卡', '钥匙', '书包', '笔记本', '水杯', '雨伞']
    locations = ['图书馆', '食堂', '教学楼', '宿舍', '操场', '实验室', '自习室', '体育馆', '校门口', '停车场']
    colors = ['黑色', '白色', '红色', '蓝色', '灰色', '金色', '粉色', '紫色']
    brands = ['苹果', '华为', '小米', '三星', 'OPPO', 'vivo', '联想', '戴尔']
    
    print(f"Generating {num_samples} training samples...")
    
    for i in range(num_samples):
        is_match = random.random() > 0.5
        
        category = random.choice(categories)
        location = random.choice(locations)
        color = random.choice(colors)
        brand = random.choice(brands) if category in ['手机', '笔记本'] else ''
        
        if category == '手机':
            lost_desc = f"{brand}{color}手机，屏幕有裂痕，背面有划痕，在{location}丢失"
            found_desc = f"{brand}{color}手机，屏幕有裂痕，背面有划痕，在{location}捡到" if is_match else f"{random.choice(brands)}{random.choice(colors)}手机，外观完好，在{random.choice(locations)}捡到"
        elif category == '钱包':
            lost_desc = f"{color}钱包，内有身份证和银行卡，在{location}丢失"
            found_desc = f"{color}钱包，内有身份证和银行卡，在{location}捡到" if is_match else f"{random.choice(colors)}钱包，内有现金，在{random.choice(locations)}捡到"
        elif category == '身份证':
            lost_desc = f"身份证，姓名张三，学号20210001，在{location}丢失"
            found_desc = f"身份证，姓名张三，学号20210001，在{location}捡到" if is_match else f"身份证，姓名李四，学号20210002，在{random.choice(locations)}捡到"
        elif category == '学生证':
            lost_desc = f"学生证，计算机学院，2021级，在{location}丢失"
            found_desc = f"学生证，计算机学院，2021级，在{location}捡到" if is_match else f"学生证，经济学院，2020级，在{random.choice(locations)}捡到"
        elif category == '书包':
            lost_desc = f"{color}书包，内有课本和文具，在{location}丢失"
            found_desc = f"{color}书包，内有课本和文具，在{location}捡到" if is_match else f"{random.choice(colors)}书包，内有笔记本电脑，在{random.choice(locations)}捡到"
        elif category == '笔记本':
            lost_desc = f"{brand}{color}笔记本，15寸屏幕，在{location}丢失"
            found_desc = f"{brand}{color}笔记本，15寸屏幕，在{location}捡到" if is_match else f"{random.choice(brands)}{random.choice(colors)}笔记本，13寸屏幕，在{random.choice(locations)}捡到"
        elif category == '钥匙':
            lost_desc = f"钥匙串，有3把钥匙，有一个小挂件，在{location}丢失"
            found_desc = f"钥匙串，有3把钥匙，有一个小挂件，在{location}捡到" if is_match else f"钥匙串，有2把钥匙，没有挂件，在{random.choice(locations)}捡到"
        elif category == '水杯':
            lost_desc = f"{color}保温杯，500ml，有轻微划痕，在{location}丢失"
            found_desc = f"{color}保温杯，500ml，有轻微划痕，在{location}捡到" if is_match else f"{random.choice(colors)}保温杯，350ml，外观完好，在{random.choice(locations)}捡到"
        elif category == '雨伞':
            lost_desc = f"{color}雨伞，折叠式，伞骨有弯曲，在{location}丢失"
            found_desc = f"{color}雨伞，折叠式，伞骨有弯曲，在{location}捡到" if is_match else f"{random.choice(colors)}雨伞，直柄式，外观完好，在{random.choice(locations)}捡到"
        elif category == '银行卡':
            lost_desc = f"工商银行卡，尾号1234，在{location}丢失"
            found_desc = f"工商银行卡，尾号1234，在{location}捡到" if is_match else f"建设银行卡，尾号5678，在{random.choice(locations)}捡到"
        
        lost_items.append(lost_desc)
        found_items.append(found_desc)
        labels.append(1 if is_match else 0)
    
    return lost_items, found_items, labels

def main():
    print("=" * 60)
    print("RNN Model Training for Lost & Found Matching System")
    print("=" * 60)
    
    num_samples = 2000
    lost_items, found_items, labels = generate_training_data(num_samples)
    
    print(f"\nData statistics:")
    print(f"Total samples: {len(labels)}")
    print(f"Positive samples (match): {sum(labels)}")
    print(f"Negative samples (no match): {len(labels) - sum(labels)}")
    
    trainer = RNNTrainer()
    
    print("\n" + "=" * 60)
    print("Training Siamese RNN Model")
    print("=" * 60)
    
    trainer.train(lost_items, found_items, labels, model_type='siamese')
    
    print("\n" + "=" * 60)
    print("Training Attention RNN Model")
    print("=" * 60)
    
    trainer2 = RNNTrainer()
    trainer2.train(lost_items, found_items, labels, model_type='attention')
    
    print("\n" + "=" * 60)
    print("Testing Model Predictions")
    print("=" * 60)
    
    test_lost = "黑色苹果手机，屏幕有裂痕，在图书馆丢失"
    test_found_match = "黑色苹果手机，屏幕有裂痕，在图书馆捡到"
    test_found_nomatch = "白色华为手机，外观完好，在食堂捡到"
    
    print(f"\nLost item: {test_lost}")
    print(f"Found item (match): {test_found_match}")
    similarity = trainer.predict(test_lost, test_found_match)
    print(f"Similarity score: {similarity:.4f} (Match: {similarity > 0.5})")
    
    print(f"\nLost item: {test_lost}")
    print(f"Found item (no match): {test_found_nomatch}")
    similarity = trainer.predict(test_lost, test_found_nomatch)
    print(f"Similarity score: {similarity:.4f} (Match: {similarity > 0.5})")
    
    print("\n" + "=" * 60)
    print("Training completed successfully!")
    print("=" * 60)

if __name__ == '__main__':
    main()
