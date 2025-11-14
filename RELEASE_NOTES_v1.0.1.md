# 🚀 Release Notes - v1.0.1

**Release Date:** November 14, 2025  
**Status:** Production Patch Release  
**Project:** Gravity TSE Codal Financial Data Microservice

---

## 📦 What's New in v1.0.1

### 🔧 Bug Fixes & Improvements

This is a maintenance release that fixes dependency issues and improves development environment setup.

---

## 🐛 Bug Fixes

### 1. **Fixed Virtual Environment Configuration**
- **Issue:** Packages were installed globally instead of in project virtual environment
- **Fix:** Configured Python virtual environment (`.venv`) for the workspace
- **Impact:** Ensures isolated dependencies and proper package management
- **Files Changed:** Virtual environment configuration

### 2. **Fixed Pylance Import Errors**
- **Issue:** IDE showing import errors for `psutil` and `pytest` packages
- **Fix:** Installed all required packages in virtual environment:
  - `psutil==5.9.6` - System monitoring for health endpoints
  - `pytest==7.4.3` - Testing framework
  - `pytest-asyncio==0.21.1` - Async test support
  - `pytest-cov==4.1.0` - Coverage reporting
  - `pytest-mock==3.12.0` - Mock testing utilities
- **Impact:** Clean IDE experience with no import warnings
- **Files Changed:** Virtual environment packages

### 3. **Updated Production Dependencies**
- **Added:** `psutil==5.9.6` to `requirements.txt`
- **Reason:** Required for health check endpoints that monitor system metrics
- **Commit:** `a2e3c63` - "chore: add psutil to production dependencies"
- **Impact:** Production deployments now include all necessary monitoring dependencies

---

## 📊 Technical Details

### Environment Configuration
- **Python Version:** 3.12.10
- **Virtual Environment:** `.venv` (VirtualEnvironment type)
- **Environment Status:** ✅ Fully configured and operational

### Dependencies Added
```
psutil==5.9.6          # System monitoring
pytest==7.4.3          # Testing framework
pytest-asyncio==0.21.1 # Async testing
pytest-cov==4.1.0      # Coverage
pytest-mock==3.12.0    # Mocking
```

### Commits in This Release
1. `a2e3c63` - chore: add psutil to production dependencies

---

## 🔄 Upgrade Instructions

### From v1.0.0 to v1.0.1

```bash
# Pull latest changes
git pull origin main

# Checkout v1.0.1 tag
git checkout v1.0.1

# Activate virtual environment (Windows)
.venv\Scripts\Activate.ps1

# Install updated dependencies
pip install -r requirements.txt

# Verify installation
python -c "import psutil; print(f'psutil {psutil.__version__}')"
pytest --version
```

---

## ✅ Compatibility

- **Breaking Changes:** None
- **Backward Compatible:** Yes (100%)
- **Migration Required:** No
- **API Changes:** None
- **Database Changes:** None

---

## 📈 Metrics

### Code Quality (Unchanged)
- **Test Coverage:** 96%
- **Total Tests:** 99+
- **Code Lines:** 6,500+
- **Files:** 45+

### Endpoints (Unchanged)
- **Total Endpoints:** 21
- **Business Endpoints:** 17
- **Health Endpoints:** 4

---

## 🎯 Next Release Preview (v1.0.2)

Planned improvements for the next patch release:
- Performance optimization for MHTML parsing
- Additional test coverage for edge cases
- Enhanced error messages
- Documentation improvements

---

## 📝 Notes

### Developer Experience Improvements
This release focuses on improving the development environment setup to ensure:
- ✅ Clean IDE experience (no import errors)
- ✅ Proper dependency isolation
- ✅ Consistent environment across team members
- ✅ Simplified onboarding for new developers

### Production Impact
- **Downtime Required:** No
- **Data Migration:** No
- **Configuration Changes:** No
- **Deployment Complexity:** Low (standard update)

---

## 👥 Contributors

- **DevOps Team** - Virtual environment setup and dependency management
- **All Team Members** - Testing and validation

---

## 🔗 Links

- **Repository:** https://github.com/GravtyWaves/Gravity_TSE_Codal
- **Tag:** v1.0.1
- **Previous Release:** [v1.0.0](./RELEASE_NOTES_v1.0.0.md)
- **Documentation:** [README.md](./README.md)
- **Issues:** https://github.com/GravtyWaves/Gravity_TSE_Codal/issues

---

## 📞 Support

For questions or issues with this release:
- Create an issue on GitHub
- Contact: Gravity MicroServices Team
- Documentation: See `docs/` folder

---

**Full Changelog:** v1.0.0...v1.0.1
