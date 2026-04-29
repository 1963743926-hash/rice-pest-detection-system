// app.js
App({
  globalData: {
    // 后端API地址 - 修改为你的服务器地址
    //apiBaseUrl: 'http://localhost:5000/api',
    apiBaseUrl: 'http://192.168.141.245:5000/api',
    
    // 疾病类别映射
    diseaseClasses: []
  },
  
  onLaunch() {
    // 检查网络状态
    wx.onNetworkStatusChange((res) => {
      if (!res.isConnected) {
        wx.showToast({
          title: '网络不可用',
          icon: 'none'
        });
      }
    });
    
    // 初始化
    this.initApp();
  },
  
  async initApp() {
    try {
      // 获取疾病类别
      await this.getDiseaseClasses();
    } catch (e) {
      console.error('初始化失败:', e);
    }
  },
  
  // 获取疾病类别
  async getDiseaseClasses() {
    try {
      const res = await new Promise((resolve, reject) => {
        wx.request({
          url: `${this.globalData.apiBaseUrl}/classes`,
          method: 'GET',
          success: (res) => resolve(res),
          fail: (err) => reject(err)
        });
      });
      
      if (res.data && res.data.success) {
        this.globalData.diseaseClasses = res.data.data;
      }
    } catch (e) {
      console.error('获取类别失败:', e);
    }
  },
  
  // 获取中文名称
  getDiseaseNameCN(classId) {
    const disease = this.globalData.diseaseClasses.find(d => d.class_id === classId);
    return disease ? disease.name_cn : '未知';
  },
  
  // 获取疾病描述
  getDiseaseDescription(classId) {
    const disease = this.globalData.diseaseClasses.find(d => d.class_id === classId);
    return disease ? disease.description : '';
  },
  
  // 获取防治措施
  getDiseaseRemedy(classId) {
    const disease = this.globalData.diseaseClasses.find(d => d.class_id === classId);
    return disease ? disease.remedy : '';
  }
})
