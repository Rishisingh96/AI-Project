# Video 5: Structured Output in LangChain - Complete Guide

## Overview
Structured output is a powerful feature in LangChain that allows you to get structured, type-safe responses from LLMs. This guide covers three main approaches to structured output:

1. **TypedDict** - Using Python's typing system
2. **Pydantic** - Using Pydantic models for validation
3. **JSON Schema** - Using JSON Schema definitions

---

## 1. TypedDict Approach

### What is TypedDict?
TypedDict is a Python feature that allows you to define dictionary types with specific keys and value types. It provides type hints for dictionaries while maintaining the flexibility of regular dictionaries.

### Basic Syntax
```python
from typing import TypedDict

class Person(TypedDict):
    name: str
    age: int
    email: str

# Usage
person: Person = {
    'name': 'John Doe',
    'age': 30,
    'email': 'john@example.com'
}
```

### Using TypedDict with LangChain

#### Example 1: Basic TypedDict Usage (Without LangChain)
```python
from typing import TypedDict

class Person(TypedDict):
    name: str
    age: int

# Create a person dictionary following the structure
new_person: Person = {
    'name': 'rishi',
    'age': 35
}

print(new_person)
# Output: {'name': 'rishi', 'age': 35}
```

**Explanation:**
- `TypedDict` allows you to define dictionary structures with specific key-value types
- It provides type hints for better IDE support and type checking
- The `: Person` annotation tells Python that this dictionary should follow the Person structure
- This is basic Python typing - not yet using LangChain

#### Example 2: TypedDict with LangChain - Product Review Analysis
```python
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from typing import TypedDict

load_dotenv()

# Define the structure for the output
class ProductReview(TypedDict):
    product_name: str
    rating: str
    pros: list[str]
    cons: list[str]
    key_features: list[str]
    overall_sentiment: str

model = ChatGoogleGenerativeAI(
    model="gemini-3.8-flash",
    temperature=0.7
)

# Create a structured output model
structured_model = model.with_structured_output(ProductReview)

# The review text
review_text = """I recently upgraded to the Samsung Galaxy S24 Ultra, and I must say, it's an absolute powerhouse! The Snapdragon 8 Gen 3 processor makes everything lightning fast-whether I'm gaming, multitasking, or editing photos. The 5000mAh battery easily lasts a full day even with heavy use, and the 45W fast charging is a lifesaver.
The S-Pen integration is a great touch for note-taking and quick sketches, though I don't use it often. What really blew me away is the 200MP camera-the night mode is stunning, capturing crisp, vibrant images even in low light. Zooming up to 100x actually works well for distant objects, but anything beyond 30x loses quality.
However, the weight and size make it a bit uncomfortable for one-handed use. Also, Samsung's One UI still comes with bloatware-why do I need five different Samsung apps for things Google already provides? The $1,300 price tag is also a hard pill to swallow.
Pros:
Insanely powerful processor (great for gaming and productivity)
Stunning 200MP camera with incredible zoom capabilities
Long battery life with fast charging
S-Pen support is unique and useful
Cons:
Bulky and heavy-not great for one-handed use
Bloatware still exists in One UI
Expensive compared to competitors"""

result = structured_model.invoke(review_text)

print("Structured Output:")
print(result)
```

**Output:**
```python
{
    'product_name': 'Samsung Galaxy S24 Ultra',
    'rating': 'Not specified',
    'pros': [
        'Insanely powerful processor (great for gaming and productivity)',
        'Stunning 200MP camera with incredible zoom capabilities',
        'Long battery life with fast charging',
        'S-Pen support is unique and useful'
    ],
    'cons': [
        'Bulky and heavy-not great for one-handed use',
        'Bloatware still exists in One UI',
        'Expensive compared to competitors'
    ],
    'key_features': [
        'Snapdragon 8 Gen 3 processor',
        '5000mAh battery',
        '45W fast charging',
        'S-Pen integration',
        '200MP camera with night mode and up to 100x zoom'
    ],
    'overall_sentiment': 'Positive'
}
```

**Explanation:**
- `ProductReview` TypedDict defines the expected structure of the LLM's response
- `model.with_structured_output(ProductReview)` tells the LLM to return data in this specific format
- The LLM automatically extracts information from the unstructured review text and organizes it according to the schema
- Each field type (str, list[str]) is enforced by the structure
- This converts free-form text into structured, type-safe data

#### Example 3: Simple Person Extraction
```python
from typing import TypedDict
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage

class Person(TypedDict):
    name: str
    age: int
    email: str

llm = ChatOpenAI(model="gpt-4", temperature=0)

structured_llm = llm.with_structured_output(Person)

result = structured_llm.invoke("Extract person info: John is 25 years old and his email is john@example.com")
print(result)
# Output: {'name': 'John', 'age': 25, 'email': 'john@example.com'}
```

#### Example 3: TypedDict with Annotated - Enhanced Field Descriptions
```python
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from typing import TypedDict, Annotated, Optional

load_dotenv()

model = ChatGoogleGenerativeAI(
    model="gemini-3.8-flash",
    temperature=0.7
)

# schema with Annotated for better descriptions
class Review(TypedDict):
    key_themes: Annotated[list[str], "Write down all the key themes discussed in the review in a list"]
    summary: Annotated[str, "A brief summary of the review"]
    sentiment: Annotated[str, "Return sentiment of the review either negative, positive or neutral"]
    pros: Annotated[Optional[list[str]], "Write down all the pros inside a list"]
    cons: Annotated[Optional[list[str]], "Write down all the cons inside a list"]

structured_model = model.with_structured_output(Review)

review_text = """I recently upgraded to the Samsung Galaxy S24 Ultra, and I must say, it's an absolute powerhouse! The Snapdragon 8 Gen 3 processor makes everything lightning fast-whether I'm gaming, multitasking, or editing photos. The 5000mAh battery easily lasts a full day even with heavy use, and the 45W fast charging is a lifesaver.

Pros:
Insanely powerful processor (great for gaming and productivity)
Stunning 200MP camera with incredible zoom capabilities
Long battery life with fast charging
S-Pen support is unique and useful

Cons:
Bulky and heavy-not great for one-handed use
Bloatware still exists in One UI
Expensive compared to competitors

Review by Nitish Singh"""

result = structured_model.invoke(review_text)

print("Structured Output:")
print(result)
```

**Output:**
```python
{
    'key_themes': [
        'Performance',
        'Battery and Charging',
        'Camera Quality',
        'Form Factor',
        'Price',
        'Software'
    ],
    'summary': 'Nitish Singh reviews the Samsung Galaxy S24 Ultra, praising its powerful Snapdragon 8 Gen 3 performance, long-lasting battery, fast charging, and advanced camera, while noting drawbacks regarding its bulky size, software bloatware, and high price tag.',
    'sentiment': 'Positive',
    'pros': [
        'Insanely powerful processor (great for gaming and productivity)',
        'Stunning 200MP camera with incredible zoom capabilities',
        'Long battery life with fast charging',
        'S-Pen support is unique and useful'
    ],
    'cons': [
        'Bulky and heavy-not great for one-handed use',
        'Bloatware still exists in One UI',
        'Expensive compared to competitors'
    ]
}
```

**Explanation:**
- `Annotated[list[str], "description"]` adds metadata/descriptions to field types
- The descriptions help the LLM better understand what each field should contain
- `Optional[list[str]]` makes fields optional - they may or may not be present in the output
- `Annotated` provides better guidance to the LLM than plain type hints
- This results in more accurate and consistent structured outputs
- The descriptions act as instructions to the LLM about how to populate each field

**Key Difference from Basic TypedDict:**
- Basic TypedDict: Only defines types (str, int, list[str])
- Annotated TypedDict: Defines types + provides descriptions/guidance to the LLM
- Annotated approach typically gives better results because the LLM has clearer instructions

#### Example 4: Product Information Extraction
```python
from typing import TypedDict, List, Optional

class Product(TypedDict):
    name: str
    price: float
    category: str
    in_stock: bool
    description: Optional[str]

class ProductList(TypedDict):
    products: List[Product]
    total_count: int

llm = ChatOpenAI(model="gpt-4", temperature=0)
structured_llm = llm.with_structured_output(ProductList)

text = """
We have three products:
1. Laptop for $999.99 in Electronics category, currently in stock. Great for gaming.
2. Phone for $699.99 in Mobile category, out of stock.
3. Headphones for $149.99 in Audio category, in stock.
"""

result = structured_llm.invoke(f"Extract product information: {text}")
print(result)
```

### Advantages of TypedDict
- **Simple and Native**: Uses Python's built-in typing system
- **No Dependencies**: Doesn't require additional libraries
- **Flexible**: Can have optional fields with `Optional[T]`
- **Type Safety**: Provides IDE autocomplete and type checking

### Limitations
- **No Runtime Validation**: Type hints are only for static analysis
- **No Default Values**: Cannot set default values for fields
- **Limited Validation**: Cannot add custom validation logic

---

## 2. Pydantic Approach

### What is Pydantic?
Pydantic is a data validation library that uses Python type annotations. It provides runtime validation, automatic type conversion, and powerful validation rules.

### Basic Syntax
```python
from pydantic import BaseModel, Field

class Person(BaseModel):
    name: str
    age: int
    email: str

# Usage
person = Person(name="John Doe", age=30, email="john@example.com")
print(person)
```

### Using Pydantic with LangChain

#### Example 1: Simple Validation
```python
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI

class Person(BaseModel):
    name: str = Field(description="Person's full name")
    age: int = Field(description="Person's age in years", ge=0, le=150)
    email: str = Field(description="Person's email address")

llm = ChatOpenAI(model="gpt-4", temperature=0)
structured_llm = llm.with_structured_output(Person)

result = structured_llm.invoke("Extract info: Sarah is 28 years old, email: sarah@example.com")
print(result)
# Output: name='Sarah' age=28 email='sarah@example.com'
```

#### Example 2: Advanced Validation with Field Constraints
```python
from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import date

class Employee(BaseModel):
    employee_id: str = Field(description="Unique employee ID", min_length=3, max_length=10)
    name: str = Field(description="Employee full name")
    department: str = Field(description="Department name")
    salary: float = Field(description="Annual salary in USD", gt=0)
    hire_date: date = Field(description="Date when employee was hired")
    is_active: bool = Field(default=True, description="Whether employee is currently active")
    manager_id: Optional[str] = Field(None, description="ID of the manager")

    @validator('employee_id')
    def employee_id_must_start_with_emp(cls, v):
        if not v.startswith('EMP'):
            raise ValueError('Employee ID must start with EMP')
        return v

llm = ChatOpenAI(model="gpt-4", temperature=0)
structured_llm = llm.with_structured_output(Employee)

text = """
New employee joined:
ID: EMP001
Name: Jane Smith
Department: Engineering
Salary: $85000
Hire date: 2024-01-15
"""

result = structured_llm.invoke(f"Extract employee information: {text}")
print(result)
```

#### Example 3: Nested Models
```python
from pydantic import BaseModel, Field
from typing import List

class Address(BaseModel):
    street: str = Field(description="Street address")
    city: str = Field(description="City name")
    state: str = Field(description="State or province")
    zip_code: str = Field(description="Postal code")
    country: str = Field(default="USA", description="Country name")

class Contact(BaseModel):
    phone: str = Field(description="Phone number")
    email: str = Field(description="Email address")

class Customer(BaseModel):
    customer_id: str = Field(description="Unique customer ID")
    name: str = Field(description="Customer name")
    address: Address = Field(description="Customer's address")
    contacts: List[Contact] = Field(description="List of contact methods")
    total_orders: int = Field(default=0, description="Total number of orders")

llm = ChatOpenAI(model="gpt-4", temperature=0)
structured_llm = llm.with_structured_output(Customer)

text = """
Customer info:
ID: CUST12345
Name: Alex Johnson
Address: 123 Main St, New York, NY 10001
Phone: +1-555-123-4567
Email: alex@example.com
Has made 15 orders
"""

result = structured_llm.invoke(f"Extract customer information: {text}")
print(result)
```

### Advantages of Pydantic
- **Runtime Validation**: Validates data at runtime
- **Automatic Type Conversion**: Converts strings to appropriate types
- **Custom Validators**: Add custom validation logic
- **Field Descriptions**: Add descriptions for better LLM understanding
- **Default Values**: Set default values for fields
- **Nested Models**: Support for complex nested structures
- **Better Error Messages**: Clear validation error messages

### Limitations
- **Additional Dependency**: Requires installing pydantic
- **Learning Curve**: More complex than TypedDict
- **Performance**: Slight overhead due to validation

---

## 3. JSON Schema Approach

### What is JSON Schema?
JSON Schema is a vocabulary for annotating and validating JSON documents. It provides a standardized way to define the structure and constraints of JSON data.

### Basic Syntax
```python
json_schema = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "age": {"type": "integer"},
        "email": {"type": "string"}
    },
    "required": ["name", "age", "email"]
}
```

### Using JSON Schema with LangChain

#### Example 1: Simple Schema
```python
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

person_schema = {
    "type": "object",
    "properties": {
        "name": {
            "type": "string",
            "description": "Person's full name"
        },
        "age": {
            "type": "integer",
            "description": "Person's age in years",
            "minimum": 0,
            "maximum": 150
        },
        "email": {
            "type": "string",
            "description": "Person's email address",
            "format": "email"
        }
    },
    "required": ["name", "age", "email"]
}

llm = ChatOpenAI(model="gpt-4", temperature=0)
structured_llm = llm.with_structured_output(person_schema)

result = structured_llm.invoke("Extract info: Mike is 35 years old, email: mike@example.com")
print(result)
```

#### Example 2: Complex Schema with Arrays and Nested Objects
```python
product_schema = {
    "type": "object",
    "properties": {
        "product_id": {
            "type": "string",
            "description": "Unique product identifier"
        },
        "name": {
            "type": "string",
            "description": "Product name"
        },
        "price": {
            "type": "number",
            "description": "Product price",
            "minimum": 0
        },
        "categories": {
            "type": "array",
            "items": {
                "type": "string"
            },
            "description": "List of product categories"
        },
        "variants": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "size": {"type": "string"},
                    "color": {"type": "string"},
                    "stock": {"type": "integer", "minimum": 0}
                },
                "required": ["size", "color", "stock"]
            },
            "description": "Product variants with size, color, and stock"
        },
        "metadata": {
            "type": "object",
            "properties": {
                "brand": {"type": "string"},
                "manufacturer": {"type": "string"},
                "release_date": {"type": "string", "format": "date"}
            }
        }
    },
    "required": ["product_id", "name", "price"]
}

llm = ChatOpenAI(model="gpt-4", temperature=0)
structured_llm = llm.with_structured_output(product_schema)

text = """
Product: Ultra Running Shoes
ID: PROD-2024-001
Price: $129.99
Categories: Sports, Footwear, Running
Variants:
- Size 10, Black, 50 in stock
- Size 10.5, Black, 30 in stock
- Size 11, White, 25 in stock
Brand: Nike
Released: 2024-03-15
"""

result = structured_llm.invoke(f"Extract product information: {text}")
print(result)
```

#### Example 3: Schema with Enum and Pattern Validation
```python
order_schema = {
    "type": "object",
    "properties": {
        "order_id": {
            "type": "string",
            "pattern": "^ORD-[0-9]{6}$",
            "description": "Order ID in format ORD-XXXXXX"
        },
        "customer_id": {
            "type": "string",
            "description": "Customer identifier"
        },
        "status": {
            "type": "string",
            "enum": ["pending", "processing", "shipped", "delivered", "cancelled"],
            "description": "Current order status"
        },
        "items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "product_id": {"type": "string"},
                    "quantity": {"type": "integer", "minimum": 1},
                    "unit_price": {"type": "number", "minimum": 0}
                },
                "required": ["product_id", "quantity", "unit_price"]
            }
        },
        "total_amount": {
            "type": "number",
            "minimum": 0,
            "description": "Total order amount"
        },
        "payment_method": {
            "type": "string",
            "enum": ["credit_card", "debit_card", "paypal", "bank_transfer"],
            "description": "Payment method used"
        }
    },
    "required": ["order_id", "customer_id", "status", "items", "total_amount"]
}

llm = ChatOpenAI(model="gpt-4", temperature=0)
structured_llm = llm.with_structured_output(order_schema)

text = """
Order: ORD-123456
Customer: CUST-789
Status: processing
Items:
- Product PROD-001, quantity 2, price $49.99 each
- Product PROD-002, quantity 1, price $29.99
Total: $129.97
Paid with credit card
"""

result = structured_llm.invoke(f"Extract order information: {text}")
print(result)
```

### Advantages of JSON Schema
- **Language Agnostic**: Works with any programming language
- **Standardized**: Industry-standard for JSON validation
- **Rich Validation**: Supports complex validation rules
- **Schema Reusability**: Can be shared across different systems
- **Documentation**: Self-documenting structure

### Limitations
- **Verbose**: More verbose than Python-based approaches
- **No Type Safety**: No IDE autocomplete or type checking
- **Manual Validation**: Need separate validation library
- **Learning Curve**: JSON Schema syntax can be complex

---

## TypedDict vs TypedDict + Annotated: Key Differences

### Basic TypedDict
```python
class Review(TypedDict):
    pros: list[str]
    cons: list[str]
    sentiment: str
```

**Characteristics:**
- Only defines data types
- No guidance to the LLM about what to extract
- LLM must infer meaning from field names
- Simple and minimal syntax
- Good for self-explanatory field names

### TypedDict + Annotated
```python
class Review(TypedDict):
    pros: Annotated[list[str], "Write down all the pros inside a list"]
    cons: Annotated[list[str], "Write down all the cons inside a list"]
    sentiment: Annotated[str, "Return sentiment of the review either negative, positive or neutral"]
```

**Characteristics:**
- Defines data types + provides descriptions
- Explicit instructions to the LLM
- Better control over output quality
- Slightly more verbose syntax
- Recommended for complex or ambiguous fields

### When to Choose Which

| Scenario | Recommended Approach | Reason |
|----------|---------------------|--------|
| Simple field names like `name`, `age`, `email` | Basic TypedDict | Field names are self-explanatory |
| Complex concepts like `key_themes`, `overall_sentiment` | TypedDict + Annotated | LLM needs guidance on what to extract |
| Enum-like fields with specific values | TypedDict + Annotated | Can specify allowed values in description |
| Optional fields | TypedDict + Annotated | Can explain when field should be present |
| Quick prototyping | Basic TypedDict | Faster to write |
| Production accuracy needed | TypedDict + Annotated | Better output consistency |

### Real-World Example Comparison

**Same Review Text with Both Approaches:**

```python
review_text = "Great product, fast shipping, but expensive"
```

**Basic TypedDict Output:**
```python
{
    'pros': ['Great product', 'fast shipping'],
    'cons': ['expensive'],
    'sentiment': 'mixed'  # Might be inconsistent
}
```

**TypedDict + Annotated Output:**
```python
{
    'pros': ['Great product', 'fast shipping'],
    'cons': ['expensive'],
    'sentiment': 'positive'  # More consistent due to clear instruction
}
```

The `Annotated` version explicitly tells the LLM to choose from "negative, positive or neutral", leading to more consistent results.

---

## Comparison of Three Approaches

| Feature | TypedDict | TypedDict + Annotated | Pydantic | JSON Schema |
|---------|-----------|---------------------|----------|-------------|
| **Type Safety** | ✅ Static only | ✅ Static only | ✅ Static + Runtime | ❌ None |
| **Runtime Validation** | ❌ No | ❌ No | ✅ Yes | ⚠️ Requires library |
| **IDE Support** | ✅ Good | ✅ Good | ✅ Excellent | ❌ Limited |
| **Learning Curve** | ✅ Easy | ✅ Easy | ⚠️ Medium | ⚠️ Medium-Hard |
| **Flexibility** | ✅ High | ✅ High | ✅ High | ✅ High |
| **Dependencies** | ✅ None | ✅ None | ⚠️ Pydantic | ⚠️ Validation lib |
| **Field Descriptions** | ❌ No | ✅ Yes | ✅ Yes | ✅ Yes |
| **Custom Validation** | ❌ No | ❌ No | ✅ Yes | ✅ Yes |
| **Default Values** | ❌ No | ❌ No | ✅ Yes | ✅ Yes |
| **Nested Structures** | ✅ Yes | ✅ Yes | ✅ Yes | ✅ Yes |
| **Language Portability** | ❌ Python only | ❌ Python only | ❌ Python only | ✅ Any language |
| **LLM Guidance** | ⚠️ Basic | ✅ Enhanced | ✅ Excellent | ✅ Good |

---

## When to Use Each Approach

### Use Basic TypedDict When:
- You need simple type hints
- The field names are self-explanatory
- You don't need detailed LLM guidance
- You want minimal dependencies
- You're working in a Python-only environment
- You want quick prototyping

### Use TypedDict + Annotated When:
- You want to provide clear descriptions to the LLM
- Field names might be ambiguous
- You need better structured output accuracy
- You want to guide the LLM on how to populate fields
- You need optional fields with clear instructions
- You want better results without Pydantic complexity
- You're working with Google Gemini models (which work well with Annotated)

### Use Pydantic When:
- You need simple type hints
- You don't need runtime validation
- You want minimal dependencies
- You're working in a Python-only environment
- You want quick prototyping

### Use Pydantic When:
- You need runtime validation
- You want automatic type conversion
- You need custom validation logic
- You want detailed error messages
- You're building production applications
- You need nested models with validation
- You want field constraints (min/max values, patterns)

### Use JSON Schema When:
- You need language-agnostic schemas
- You're working with multiple programming languages
- You need to share schemas across systems
- You're integrating with non-Python systems
- You need standardized validation

---

## Advanced Patterns

### 1. Union Types with TypedDict
```python
from typing import TypedDict, Union

class Book(TypedDict):
    type: str
    title: str
    author: str
    isbn: str

class Movie(TypedDict):
    type: str
    title: str
    director: str
    duration: int

MediaItem = Union[Book, Movie]

llm = ChatOpenAI(model="gpt-4", temperature=0)
structured_llm = llm.with_structured_output(MediaItem)

result = structured_llm.invoke("Extract info: The Great Gatsby by F. Scott Fitzgerald, ISBN 978-0743273565")
```

### 2. Enum with Pydantic
```python
from pydantic import BaseModel, Field
from enum import Enum

class Status(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    PENDING = "pending"

class User(BaseModel):
    name: str
    status: Status = Field(description="User status")

llm = ChatOpenAI(model="gpt-4", temperature=0)
structured_llm = llm.with_structured_output(User)
```

### 3. Conditional Schema with JSON Schema
```python
conditional_schema = {
    "type": "object",
    "properties": {
        "document_type": {
            "type": "string",
            "enum": ["invoice", "receipt", "contract"]
        },
        "content": {
            "type": "object",
            "description": "Document content varies by type"
        }
    },
    "if": {
        "properties": {"document_type": {"const": "invoice"}}
    },
    "then": {
        "properties": {
            "content": {
                "properties": {
                    "invoice_number": {"type": "string"},
                    "amount": {"type": "number"},
                    "due_date": {"type": "string"}
                }
            }
        }
    }
}
```

---

## Best Practices

### 1. Field Descriptions
Always add clear descriptions to help the LLM understand what each field should contain:

```python
# Good
class Product(BaseModel):
    name: str = Field(description="The product name as displayed to customers")
    price: float = Field(description="Price in USD, excluding tax")

# Bad
class Product(BaseModel):
    name: str
    price: float
```

### 2. Validation Constraints
Use validation constraints to ensure data quality:

```python
class User(BaseModel):
    age: int = Field(ge=0, le=120, description="Age in years")
    email: str = Field(regex=r'^[^@]+@[^@]+\.[^@]+$', description="Valid email address")
```

### 3. Optional Fields
Mark fields as optional when they might not always be present:

```python
from typing import Optional

class Person(TypedDict):
    name: str
    age: Optional[int] = None
    email: Optional[str] = None
```

### 4. Error Handling
Always handle potential validation errors:

```python
try:
    result = structured_llm.invoke(input_text)
except Exception as e:
    print(f"Validation error: {e}")
    # Handle error appropriately
```

### 5. Testing
Test your structured outputs with various inputs:

```python
test_cases = [
    "Simple case with all fields",
    "Case with missing optional fields",
    "Case with edge values",
    "Case with nested structures"
]

for test in test_cases:
    result = structured_llm.invoke(test)
    print(f"Input: {test}")
    print(f"Output: {result}\n")
```

---

## Common Pitfalls and Solutions

### Pitfall 1: Incorrect Field Names
**Problem**: LLM doesn't understand what field to extract
**Solution**: Use clear, descriptive field names and add descriptions

### Pitfall 2: Missing Required Fields
**Problem**: LLM doesn't provide all required fields
**Solution**: Make fields optional if they're not always present, or provide better context

### Pitfall 3: Type Mismatches
**Problem**: LLM provides wrong data type
**Solution**: Use Pydantic for automatic type conversion, or be more specific in descriptions

### Pitfall 4: Nested Structure Complexity
**Problem**: Complex nested structures confuse the LLM
**Solution**: Break down into simpler structures or use intermediate steps

### Pitfall 5: Over-specification
**Problem**: Too many validation rules constrain the LLM
**Solution**: Start with simple validation, add constraints gradually

---

## Real-World Examples

### Example 1: Resume Parser
```python
from pydantic import BaseModel, Field
from typing import List, Optional

class Experience(BaseModel):
    company: str = Field(description="Company name")
    position: str = Field(description="Job title")
    start_date: str = Field(description="Start date (YYYY-MM)")
    end_date: Optional[str] = Field(None, description="End date or 'present'")
    description: str = Field(description="Job responsibilities")

class Education(BaseModel):
    institution: str = Field(description="School/University name")
    degree: str = Field(description="Degree obtained")
    field: str = Field(description="Field of study")
    graduation_year: int = Field(description="Year of graduation")

class Resume(BaseModel):
    name: str = Field(description="Candidate's full name")
    email: str = Field(description="Email address")
    phone: str = Field(description="Phone number")
    experiences: List[Experience] = Field(description="Work experience")
    education: List[Education] = Field(description="Educational background")
    skills: List[str] = Field(description="Technical and soft skills")

llm = ChatOpenAI(model="gpt-4", temperature=0)
structured_llm = llm.with_structured_output(Resume)
```

### Example 2: Medical Record Extractor
```python
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date

class Medication(BaseModel):
    name: str = Field(description="Medication name")
    dosage: str = Field(description="Dosage amount")
    frequency: str = Field(description="How often to take")

class Diagnosis(BaseModel):
    condition: str = Field(description="Medical condition name")
    icd_code: Optional[str] = Field(None, description="ICD-10 code if available")
    diagnosed_date: Optional[date] = Field(None, description="Date of diagnosis")

class MedicalRecord(BaseModel):
    patient_id: str = Field(description="Patient identifier")
    patient_name: str = Field(description="Patient name")
    age: int = Field(description="Patient age")
    diagnoses: List[Diagnosis] = Field(description="List of diagnoses")
    medications: List[Medication] = Field(description="Current medications")
    allergies: List[str] = Field(description="Known allergies")

llm = ChatOpenAI(model="gpt-4", temperature=0)
structured_llm = llm.with_structured_output(MedicalRecord)
```

### Example 3: Financial Transaction Analyzer
```python
from pydantic import BaseModel, Field
from typing import List
from enum import Enum

class TransactionType(str, Enum):
    INCOME = "income"
    EXPENSE = "expense"
    TRANSFER = "transfer"

class Transaction(BaseModel):
    transaction_id: str = Field(description="Unique transaction ID")
    date: str = Field(description="Transaction date (YYYY-MM-DD)")
    amount: float = Field(description="Transaction amount")
    currency: str = Field(default="USD", description="Currency code")
    category: str = Field(description="Transaction category")
    transaction_type: TransactionType = Field(description="Type of transaction")
    description: str = Field(description="Transaction description")
    merchant: Optional[str] = Field(None, description="Merchant name if applicable")

class FinancialSummary(BaseModel):
    period: str = Field(description="Time period covered")
    total_income: float = Field(description="Total income amount")
    total_expenses: float = Field(description="Total expenses amount")
    net_balance: float = Field(description="Net balance (income - expenses)")
    transactions: List[Transaction] = Field(description="List of transactions")
    top_categories: List[str] = Field(description="Top spending categories")

llm = ChatOpenAI(model="gpt-4", temperature=0)
structured_llm = llm.with_structured_output(FinancialSummary)
```

---

## Performance Tips

### 1. Cache Structured LLM Instances
```python
# Create once, reuse multiple times
structured_llm = llm.with_structured_output(MyModel)

# Use for multiple calls
result1 = structured_llm.invoke(input1)
result2 = structured_llm.invoke(input2)
```

### 2. Batch Processing
```python
from langchain_core.batch import Batch

structured_llm = llm.with_structured_output(MyModel)
batch = Batch(llm=structured_llm)

results = batch.invoke([input1, input2, input3])
```

### 3. Temperature Settings
- Use `temperature=0` for consistent, deterministic outputs
- Use higher temperature (0.1-0.3) for more creative variations
- Avoid high temperatures (>0.5) for structured outputs

### 4. Model Selection
- GPT-4: Best for complex structures and validation
- GPT-3.5: Good for simple structures, faster and cheaper
- Consider model cost vs. accuracy trade-offs

---

## Integration with Other LangChain Features

### 1. Chains with Structured Output
```python
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

prompt = ChatPromptTemplate.from_template(
    "Extract the following information from this text: {text}\n"
    "Return the result in the specified format."
)

chain = prompt | llm.with_structured_output(MyModel)

result = chain.invoke({"text": "Your input text here"})
```

### 2. RAG with Structured Output
```python
from langchain_core.runnables import RunnablePassthrough

retriever = vector_store.as_retriever()

def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

rag_chain = (
    {"context": retriever | format_docs, "question": RunnablePassthrough()}
    | prompt
    | llm.with_structured_output(AnswerModel)
)
```

### 3. Agents with Structured Output
```python
from langchain.agents import create_tool_calling_agent, AgentExecutor

tools = [tool1, tool2, tool3]
agent = create_tool_calling_agent(llm, tools, prompt)
agent_executor = AgentExecutor(agent=agent, tools=tools)

result = agent_executor.invoke({"input": "Your question"})
```

---

## Troubleshooting

### Issue: "Validation Error"
**Symptoms**: Pydantic validation fails
**Solutions**:
- Check field types match expected values
- Add more descriptive field descriptions
- Make optional fields truly optional
- Use `Field(..., description="...")` for better context

### Issue: "Missing Required Field"
**Symptoms**: LLM doesn't provide all required fields
**Solutions**:
- Provide more context in the prompt
- Make fields optional if they're not always present
- Use `if-then` conditional validation in JSON Schema
- Break down complex requests into simpler ones

### Issue: "Type Conversion Error"
**Symptoms**: String provided when number expected
**Solutions**:
- Use Pydantic for automatic type conversion
- Add format specifications in JSON Schema
- Be more specific in field descriptions
- Pre-process input if needed

### Issue: "Nested Structure Failure"
**Symptoms**: LLM struggles with complex nested structures
**Solutions**:
- Simplify the structure
- Use intermediate extraction steps
- Provide examples in the prompt
- Consider using a chain of extractions

---

## Conclusion

Structured output in LangChain is a powerful feature that enables you to get type-safe, validated responses from LLMs. The three approaches - TypedDict, Pydantic, and JSON Schema - each have their strengths:

- **TypedDict**: Simple, native Python approach for quick prototyping
- **Pydantic**: Production-ready with runtime validation and custom logic
- **JSON Schema**: Language-agnostic for cross-system integration

Choose the approach that best fits your use case, requirements, and technical constraints. Always test thoroughly and iterate on your schema designs based on real-world performance.

---

## Further Resources

- [LangChain Documentation - Structured Output](https://python.langchain.com/docs/modules/model_io/structured_output/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [JSON Schema Specification](https://json-schema.org/)
- [Python typing Module](https://docs.python.org/3/library/typing.html)

---

## Practice Exercises

1. Create a TypedDict for extracting book information (title, author, publication year, genre)
2. Build a Pydantic model for a user registration form with validation
3. Design a JSON Schema for a product catalog with nested categories
4. Implement a chain that extracts structured data from unstructured text
5. Create a RAG system that returns structured answers with citations

---

*Happy Learning! 🚀*
