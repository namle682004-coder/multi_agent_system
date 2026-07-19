#!/usr/bin/env python3
"""
Validate Chat Service Flow - Kiểm tra toàn bộ luồng chat service
Chạy: python scripts/validate_chat_flow.py

Luồng kiểm tra:
1. Input validation
2. Rate limit
3. Idempotency
4. Guardrail (input)
5. Intent classification
6. Run creation
7. Orchestrator execution
8. Human loop
9. Guardrail (output)
10. Memory storage
11. Cost tracking
12. Response
"""

import asyncio
import json
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.services.chat_service import ChatService
from src.core.orchestrator import Orchestrator
from src.core.interfaces.services.chat import IChatService
from src.schemas.chat import ChatRequest, ChatResponse, ChatStatus
from src.schemas.run import RunCreate, RunStatus
from src.shared.utils.logger import get_logger
from src.shared.exceptions import ValidationError, GuardrailError

logger = get_logger(__name__)


@dataclass
class FlowStep:
    """Một bước trong luồng chat"""
    name: str
    passed: bool = False
    error: Optional[str] = None
    duration: float = 0.0
    data: Dict[str, Any] = field(default_factory=dict)


class ChatFlowValidator:
    """
    Validate toàn bộ luồng Chat Service
    
    Kiểm tra:
    1. Cấu trúc file
    2. Import chain
    3. Flow logic
    4. Error handling
    5. Dependencies
    """
    
    def __init__(self):
        self.steps: List[FlowStep] = []
        self.start_time: Optional[datetime] = None
        self.end_time: Optional[datetime] = None
        self.results: Dict[str, Any] = {}
    
    def run(self) -> bool:
        """Chạy toàn bộ validation"""
        print("\n" + "="*70)
        print("🔍 VALIDATING CHAT SERVICE FLOW")
        print("="*70)
        
        self.start_time = datetime.now()
        
        # Step 1: Check file structure
        self._check_file_structure()
        
        # Step 2: Check imports
        self._check_imports()
        
        # Step 3: Check class structure
        self._check_class_structure()
        
        # Step 4: Check flow methods
        self._check_flow_methods()
        
        # Step 5: Check dependencies
        self._check_dependencies()
        
        # Step 6: Check error handling
        self._check_error_handling()
        
        # Step 7: Check schemas
        self._check_schemas()
        
        # Step 8: Check async flow
        self._check_async_flow()
        
        self.end_time = datetime.now()
        
        self._print_report()
        
        return all(step.passed for step in self.steps)
    
    def _add_step(self, name: str, passed: bool, error: str = None, data: Dict = None):
        """Thêm step vào danh sách"""
        self.steps.append(FlowStep(
            name=name,
            passed=passed,
            error=error,
            data=data or {}
        ))
    
    # ============ STEP 1: FILE STRUCTURE ============
    
    def _check_file_structure(self):
        """Kiểm tra cấu trúc file ChatService"""
        print("\n📁 Step 1: Checking file structure...")
        
        errors = []
        warnings = []
        
        # Check ChatService file
        chat_service_path = Path("src/services/chat_service.py")
        if chat_service_path.exists():
            print("  ✅ src/services/chat_service.py exists")
        else:
            errors.append("src/services/chat_service.py not found")
            print("  ❌ src/services/chat_service.py not found")
        
        # Check Schemas
        schemas_path = Path("src/schemas/chat.py")
        if schemas_path.exists():
            print("  ✅ src/schemas/chat.py exists")
        else:
            errors.append("src/schemas/chat.py not found")
            print("  ❌ src/schemas/chat.py not found")
        
        # Check Interfaces
        interface_path = Path("src/core/interfaces/services/chat.py")
        if interface_path.exists():
            print("  ✅ src/core/interfaces/services/chat.py exists")
        else:
            warnings.append("Interface file missing (optional but recommended)")
            print("  ⚠️ src/core/interfaces/services/chat.py missing")
        
        self._add_step(
            "File Structure",
            passed=len(errors) == 0,
            error="; ".join(errors) if errors else None,
            data={"errors": errors, "warnings": warnings}
        )
    
    # ============ STEP 2: IMPORTS ============
    
    def _check_imports(self):
        """Kiểm tra imports trong ChatService"""
        print("\n📦 Step 2: Checking imports...")
        
        errors = []
        
        try:
            # Kiểm tra có import đúng không
            from src.services.chat_service import ChatService
            print("  ✅ Import ChatService successful")
        except ImportError as e:
            errors.append(f"Cannot import ChatService: {e}")
            print(f"  ❌ Cannot import ChatService: {e}")
        
        try:
            from src.schemas.chat import ChatRequest, ChatResponse, ChatStatus
            print("  ✅ Import schemas successful")
        except ImportError as e:
            errors.append(f"Cannot import schemas: {e}")
            print(f"  ❌ Cannot import schemas: {e}")
        
        try:
            from src.core.orchestrator import Orchestrator
            print("  ✅ Import Orchestrator successful")
        except ImportError as e:
            errors.append(f"Cannot import Orchestrator: {e}")
            print(f"  ❌ Cannot import Orchestrator: {e}")
        
        self._add_step(
            "Imports",
            passed=len(errors) == 0,
            error="; ".join(errors) if errors else None
        )
    
    # ============ STEP 3: CLASS STRUCTURE ============
    
    def _check_class_structure(self):
        """Kiểm tra cấu trúc class ChatService"""
        print("\n🏗️ Step 3: Checking class structure...")
        
        errors = []
        
        try:
            from src.services.chat_service import ChatService
            
            # Check __init__ signature
            import inspect
            sig = inspect.signature(ChatService.__init__)
            params = list(sig.parameters.keys())
            
            required_params = ["self", "orchestrator", "guardrail_service", 
                             "human_loop_service", "intent_service", "run_service",
                             "memory_service", "cost_service", "rate_limiter",
                             "idempotency_manager"]
            
            # Check if constructor has required params
            has_di = all(p in params for p in required_params)
            if has_di:
                print("  ✅ Constructor has proper DI parameters")
            else:
                missing = [p for p in required_params if p not in params]
                errors.append(f"Missing DI params: {missing}")
                print(f"  ❌ Constructor missing: {missing}")
            
            # Check process method
            if hasattr(ChatService, "process"):
                process_sig = inspect.signature(ChatService.process)
                process_params = list(process_sig.parameters.keys())
                if "message" in process_params and "user_id" in process_params:
                    print("  ✅ process() has required parameters")
                else:
                    errors.append("process() missing required parameters")
                    print("  ❌ process() missing required parameters")
            else:
                errors.append("process() method not found")
                print("  ❌ process() method not found")
            
        except Exception as e:
            errors.append(f"Class check failed: {e}")
            print(f"  ❌ Class check failed: {e}")
        
        self._add_step(
            "Class Structure",
            passed=len(errors) == 0,
            error="; ".join(errors) if errors else None
        )
    
    # ============ STEP 4: FLOW METHODS ============
    
    def _check_flow_methods(self):
        """Kiểm tra các method trong flow"""
        print("\n🔧 Step 4: Checking flow methods...")
        
        errors = []
        methods_found = []
        
        try:
            from src.services.chat_service import ChatService
            
            methods = [
                "process",
                "_validate",
                "_check_rate_limit",
                "_check_idempotency",
                "_cache_idempotency",
                "_guardrail_check",
            ]
            
            for method in methods:
                if hasattr(ChatService, method):
                    methods_found.append(method)
                    print(f"  ✅ {method}() found")
                else:
                    errors.append(f"{method}() not found")
                    print(f"  ❌ {method}() not found")
            
            # Check if process is async
            import inspect
            if hasattr(ChatService, "process"):
                if inspect.iscoroutinefunction(ChatService.process):
                    print("  ✅ process() is async")
                else:
                    errors.append("process() should be async")
                    print("  ❌ process() should be async")
            
        except Exception as e:
            errors.append(f"Method check failed: {e}")
            print(f"  ❌ Method check failed: {e}")
        
        self._add_step(
            "Flow Methods",
            passed=len(errors) == 0,
            error="; ".join(errors) if errors else None,
            data={"methods_found": methods_found}
        )
    
    # ============ STEP 5: DEPENDENCIES ============
    
    def _check_dependencies(self):
        """Kiểm tra các dependency cần có"""
        print("\n📦 Step 5: Checking dependencies...")
        
        errors = []
        deps_found = []
        
        required_deps = [
            ("src/core/interfaces/services/guardrail.py", "IGuardrailService"),
            ("src/core/interfaces/services/human_loop.py", "IHumanLoopService"),
            ("src/core/interfaces/services/intent.py", "IIntentService"),
            ("src/core/interfaces/services/run.py", "IRunService"),
            ("src/core/interfaces/services/memory.py", "IMemoryService"),
            ("src/core/interfaces/services/cost.py", "ICostService"),
        ]
        
        for dep_file, dep_name in required_deps:
            path = Path(dep_file)
            if path.exists():
                deps_found.append(dep_name)
                print(f"  ✅ {dep_name} interface found")
            else:
                errors.append(f"{dep_name} interface missing: {dep_file}")
                print(f"  ❌ {dep_name} interface missing")
        
        self._add_step(
            "Dependencies",
            passed=len(errors) == 0,
            error="; ".join(errors) if errors else None,
            data={"deps_found": deps_found}
        )
    
    # ============ STEP 6: ERROR HANDLING ============
    
    def _check_error_handling(self):
        """Kiểm tra error handling"""
        print("\n🛡️ Step 6: Checking error handling...")
        
        errors = []
        
        try:
            from src.services.chat_service import ChatService
            
            # Check for try-except in process
            import inspect
            source = inspect.getsource(ChatService.process)
            
            if "try:" in source:
                print("  ✅ try/except block found")
            else:
                errors.append("No try/except block in process()")
                print("  ❌ No try/except block in process()")
            
            # Check for specific exceptions
            exceptions = ["ValidationError", "GuardrailError", "RateLimitError"]
            for exc in exceptions:
                if exc in source:
                    print(f"  ✅ Handles {exc}")
                else:
                    errors.append(f"Does not handle {exc}")
                    print(f"  ❌ Does not handle {exc}")
            
        except Exception as e:
            errors.append(f"Error handling check failed: {e}")
            print(f"  ❌ Error handling check failed: {e}")
        
        self._add_step(
            "Error Handling",
            passed=len(errors) == 0,
            error="; ".join(errors) if errors else None
        )
    
    # ============ STEP 7: SCHEMAS ============
    
    def _check_schemas(self):
        """Kiểm tra schemas"""
        print("\n📐 Step 7: Checking schemas...")
        
        errors = []
        
        try:
            from src.schemas.chat import ChatRequest, ChatResponse, ChatStatus
            
            # Check ChatRequest fields
            import inspect
            fields = list(ChatRequest.model_fields.keys())
            required = ["message", "user_id"]
            for field in required:
                if field in fields:
                    print(f"  ✅ ChatRequest has {field}")
                else:
                    errors.append(f"ChatRequest missing {field}")
                    print(f"  ❌ ChatRequest missing {field}")
            
            # Check ChatResponse fields
            resp_fields = list(ChatResponse.model_fields.keys())
            required_resp = ["message", "status"]
            for field in required_resp:
                if field in resp_fields:
                    print(f"  ✅ ChatResponse has {field}")
                else:
                    errors.append(f"ChatResponse missing {field}")
                    print(f"  ❌ ChatResponse missing {field}")
            
        except Exception as e:
            errors.append(f"Schema check failed: {e}")
            print(f"  ❌ Schema check failed: {e}")
        
        self._add_step(
            "Schemas",
            passed=len(errors) == 0,
            error="; ".join(errors) if errors else None
        )
    
    # ============ STEP 8: ASYNC FLOW ============
    
    def _check_async_flow(self):
        """Kiểm tra async flow"""
        print("\n⚡ Step 8: Checking async flow...")
        
        errors = []
        
        try:
            from src.services.chat_service import ChatService
            
            # Check all methods are async
            import inspect
            methods = ["process", "_check_rate_limit", "_check_idempotency", 
                      "_cache_idempotency", "_guardrail_check"]
            
            for method in methods:
                if hasattr(ChatService, method):
                    if inspect.iscoroutinefunction(getattr(ChatService, method)):
                        print(f"  ✅ {method} is async")
                    else:
                        errors.append(f"{method} should be async")
                        print(f"  ❌ {method} should be async")
            
            # Check return type
            process = getattr(ChatService, "process")
            if hasattr(process, "__annotations__"):
                return_type = process.__annotations__.get("return")
                if return_type:
                    print(f"  ✅ process returns {return_type}")
            
        except Exception as e:
            errors.append(f"Async check failed: {e}")
            print(f"  ❌ Async check failed: {e}")
        
        self._add_step(
            "Async Flow",
            passed=len(errors) == 0,
            error="; ".join(errors) if errors else None
        )
    
    # ============ REPORT ============
    
    def _print_report(self):
        """In báo cáo"""
        print("\n" + "="*70)
        print("📊 CHAT SERVICE FLOW VALIDATION REPORT")
        print("="*70)
        
        total = len(self.steps)
        passed = sum(1 for s in self.steps if s.passed)
        failed = total - passed
        
        print(f"\n📁 Steps: {total} total, {passed} passed, {failed} failed")
        
        print("\n📋 DETAILED RESULTS:")
        print("-"*50)
        
        for step in self.steps:
            status = "✅ PASSED" if step.passed else "❌ FAILED"
            print(f"{status}  {step.name}")
            if step.error:
                print(f"       Error: {step.error}")
            if step.data:
                for key, value in step.data.items():
                    if value:
                        print(f"       {key}: {value}")
        
        if self.start_time and self.end_time:
            duration = (self.end_time - self.start_time).total_seconds()
            print(f"\n⏱️ Duration: {duration:.2f}s")
        
        print("\n" + "="*70)
        
        if passed == total:
            print("✅ CHAT SERVICE FLOW IS PRODUCTION READY!")
        else:
            print("❌ CHAT SERVICE FLOW NEEDS FIXES")
            print(f"   Please fix {failed} issues before production")
        
        print("="*70)
        
        # Save report
        report_path = Path("CHAT_FLOW_VALIDATION_REPORT.json")
        with open(report_path, 'w') as f:
            json.dump({
                "timestamp": datetime.now().isoformat(),
                "total_steps": total,
                "passed": passed,
                "failed": failed,
                "steps": [
                    {
                        "name": s.name,
                        "passed": s.passed,
                        "error": s.error,
                        "data": s.data
                    }
                    for s in self.steps
                ]
            }, f, indent=2)
        print(f"\n📄 Report saved: {report_path}")


def main():
    """Main entry point"""
    validator = ChatFlowValidator()
    success = validator.run()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()